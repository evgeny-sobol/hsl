"""Splicing compiled fragments into vanilla text: single-line block expansion,
flat-abort normalization, reindentation, injection, and EOF brace balancing.
"""
import re
from modules.paradox_text import (
    _skip_string, _skip_comment, _match_closing_brace,
    _iter_named_blocks, _iter_top_level_blocks, _in_comment_or_string,
    _SL_TOKEN,
)


def _line_indent(text, pos):
    """Leading whitespace of the line that holds `pos`, used as the indent of an
    expanded block. Text that precedes the block on its line (for example
    `cost = 75 ai_will_do = { ... }`) is not part of that indent."""
    line_start = text.rfind('\n', 0, pos) + 1
    end = line_start
    while end < pos and text[end] in ' \t':
        end += 1
    return text[line_start:end]


def _reflow_single_line_body(inner, base_indent):
    toks = _SL_TOKEN.findall(inner)
    if not toks:
        return None
    lines = []
    indent = 1
    cur = []

    def flush():
        if cur:
            lines.append(base_indent + ('\t' * indent) + ' '.join(cur))
            cur.clear()

    for t in toks:
        if t == '{':
            cur.append('{')
            flush()
            indent += 1
        elif t == '}':
            flush()
            indent -= 1
            lines.append(base_indent + ('\t' * indent) + '}')
        else:
            cur.append(t)
            if len(cur) == 3:
                flush()
    flush()
    return '\n'.join(lines)


def _single_line_rep(name, block_text, indent):
    """Multi-line form of `name = { block_text }`, the name sitting at `indent`."""
    body = _reflow_single_line_body(block_text.strip(), indent)
    if body is None:
        return f"{name} = {{\n{indent}}}"
    return f"{name} = {{\n{body}\n{indent}}}"


def expand_single_line_blocks_multi(text, names):
    """Expand every single-line `name = { ... }` block for ALL given names in
    ONE pass. A compiled regex locates `name = {` candidates; comment/string
    false positives are filtered per match.

    Nested same-line blocks (`outer = { name = { ... } }`) are left alone here:
    the enclosing block's expansion covers them, and a target that is still
    single-line is expanded by expand_injection_targets in includes.py.
    """
    names = [n for n in names if n]
    if not names:
        return text
    # Longest-first alternation so `decision_5` wins over `decision`.
    alt = "|".join(re.escape(n) for n in sorted(set(names), key=len, reverse=True))
    pat = re.compile(r"\b(" + alt + r")\b[ \t\r\n]*=[ \t\r\n]*\{")

    out = []
    pos = 0
    for m in pat.finditer(text):
        start = m.start()
        line_start = text.rfind('\n', 0, start) + 1
        # Skip a match that sits inside a comment or a string on its line.
        if _in_comment_or_string(text, line_start, start):
            continue
        # Nested on the same line (`POR = { country_event = { id = x } }`): an
        # enclosing block that is expanded covers it, so leave it as-is here.
        # expand_injection_targets handles it when an include injects into it.
        if '{' in text[line_start:start]:
            continue
        open_pos = m.end()                      # index just after '{'
        try:
            close_pos = _match_closing_brace(text, open_pos)
        except ValueError:
            continue
        block_text = text[open_pos:close_pos]
        if '\n' in block_text:                  # multi-line already; leave as-is
            continue
        out.append(text[pos:start])
        out.append(_single_line_rep(m.group(1), block_text, _line_indent(text, start)))
        pos = close_pos + 1
    out.append(text[pos:])
    return "".join(out)


def closing_brace_alone(text, close_pos):
    """True when the '}' at close_pos is the first character on its line."""
    return text[text.rfind('\n', 0, close_pos) + 1:close_pos].strip() == ''


def block_name_start(text, open_pos, name):
    """Index of `name` in the `name = {` whose '{' is at open_pos - 1."""
    i = open_pos - 2
    while i >= 0 and text[i] in ' \t\r\n':
        i -= 1
    if i < 0 or text[i] != '=':
        raise ValueError(f"Internal error: no '=' in front of block '{name}'")
    i -= 1
    while i >= 0 and text[i] in ' \t\r\n':
        i -= 1
    start = i - len(name) + 1
    if start < 0 or text[start:i + 1] != name:
        raise ValueError(f"Internal error: block name '{name}' not found")
    return start


def block_edit(text, name_start, open_pos, close_pos, name):
    """Edit (start, end, replacement) that makes the block `name = { ... }` ready
    for injection: a single-line block is reflowed (nested blocks included), a
    multi-line block whose '}' shares its line with text gets that '}' moved
    onto its own line. Returns None when the block is already ready."""
    block_text = text[open_pos:close_pos]
    indent = _line_indent(text, name_start)
    if '\n' not in block_text:
        return (name_start, close_pos + 1,
                _single_line_rep(name, block_text, indent))
    if closing_brace_alone(text, close_pos):
        return None
    cut = open_pos + len(block_text.rstrip(' \t\r'))
    return (cut, close_pos + 1, f"\n{indent}}}")


def _count_top_level_stmts(inner):
    """Count top-level statements (`key = value` / `key = { ... }`) in a trigger
    block body, ignoring comments, strings, and nested braces."""
    count = 0
    depth = 0
    i = 0
    n = len(inner)
    while i < n:
        c = inner[i]
        if c == '#':
            i = _skip_comment(inner, i)
            continue
        if c == '"':
            i = _skip_string(inner, i)
            continue
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
        elif c == '=' and depth == 0:
            count += 1
        i += 1
    return count


def _normalize_flat_aborts(text):
    """Wrap any flat `abort = { ... }` (a top-level plan block whose abort has no
    direct OR child) into `abort = { OR = { ... } }`, so an include that
    navigates abort:/OR: can add a branch. When the flat abort has 2+ direct
    conditions, wrap them in `AND = { ... }` inside `OR = { ... }` so the
    vanilla implicit-AND semantics are preserved. OR-form and missing aborts
    are left as-is. Operates on an in-memory copy only. Applied bottom-up so
    offsets stay valid."""
    edits = []
    for name, o, c in _iter_top_level_blocks(text):
        ablocks = list(_iter_named_blocks(text, "abort", o, c))
        if not ablocks:
            continue
        ao, ac = ablocks[0]
        if list(_iter_named_blocks(text, "OR", ao, ac)):
            continue
        inner = text[ao:ac]
        astart = text.rfind("abort", o, ao)
        base = _line_indent(text, astart)
        inner_lines = inner.strip("\n").split("\n")
        if _count_top_level_stmts(inner) >= 2:
            wrapped = "\n".join(
                (base + "\t\t\t" + l.strip()) if l.strip() else ""
                for l in inner_lines
            ).strip("\n")
            replacement = (
                f"abort = {{\n{base}\tOR = {{\n{base}\t\tAND = {{\n"
                f"{wrapped}\n{base}\t\t}}\n{base}\t}}\n{base}}}"
            )
        else:
            wrapped = "\n".join(
                (base + "\t\t" + l.strip()) if l.strip() else ""
                for l in inner_lines
            ).strip("\n")
            replacement = f"abort = {{\n{base}\tOR = {{\n{wrapped}\n{base}\t}}\n{base}}}"
        edits.append((astart, ac + 1, replacement))
    for s, e, r in sorted(edits, key=lambda t: t[0], reverse=True):
        text = text[:s] + r + text[e:]
    return text


def reindent_fragment(fragment, content_indent):
    """Prefix every non-empty line of `fragment` with `content_indent`.
    `fragment` is expected to use '\\t' indentation starting from column 0."""
    out = []
    for line in fragment.splitlines():
        if line.strip() == '':
            out.append('')
        else:
            out.append(content_indent + line)
    return '\n'.join(out)


def splice_injections(text, injections):
    """
    Apply a list of (insert_pos, payload_text) to `text`.

    `payload_text` is the already-reindented block of lines to insert
    immediately before `insert_pos` (the closing brace). Applied from the
    bottom up so earlier offsets stay valid. Text is '\\n'-only: files are read
    in text mode, which normalizes CRLF.
    """
    for insert_pos, payload in sorted(injections, key=lambda t: t[0], reverse=True):
        # Ensure the injected content sits on its own line(s) ending before '}'.
        chunk = payload.rstrip('\n') + '\n'
        text = text[:insert_pos] + chunk + text[insert_pos:]
    return text


# =============================================================================
# ORCHESTRATION  (compile_fragment is injected so this stays lark-free/testable)
# =============================================================================


def _eof_brace_deficit(text):
    """Net unclosed '{' at EOF (comments and strings ignored), plus whether the
    running depth ever went negative. A negative excursion means a stray or
    misplaced '}' — a real structural defect, not a simple unterminated tail."""
    i = 0
    n = len(text)
    depth = 0
    went_negative = False
    while i < n:
        c = text[i]
        if c == '#':
            i = _skip_comment(text, i)
            continue
        if c == '"':
            i = _skip_string(text, i)
            continue
        if c == '{':
            depth += 1
            i += 1
            continue
        if c == '}':
            depth -= 1
            if depth < 0:
                went_negative = True
            i += 1
            continue
        i += 1
    return depth, went_negative


def normalize_eof_braces(text):
    """Append the trailing top-level '}' that some vanilla/mod files omit.

    HoI4's engine tolerates a missing closing brace at end of file (it auto-
    closes at EOF), so certain common/ideas files ship structurally sound right
    up to the final block yet leave the outermost block unclosed. A strict
    brace matcher can't splice into such a file. This restores the missing
    closer(s) so the delta can be injected, exactly matching engine behaviour.

    Acts ONLY when the deficit is a clean unterminated tail: a positive net of
    unclosed '{' AND depth never went negative. Balanced files and genuine
    defects (extra or misplaced '}') are returned unchanged so they still
    surface as real errors instead of being silently masked.
    """
    deficit, went_negative = _eof_brace_deficit(text)
    if deficit <= 0 or went_negative:
        return text
    return text + '\n' + '\n'.join('}' for _ in range(deficit)) + '\n'
