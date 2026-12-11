"""Low-level scanning of Paradox (Clausewitz) script text: comment and string
skipping, brace matching, block iteration, indentation and text edits. No HSL
knowledge.

Every scanner here is built on iter_struct, the one loop that knows how
comments and strings hide braces.
"""
import re

_STRUCT_CHAR = re.compile(r'[{}#"]')
# A top-level `name = {` with an ASCII identifier name.
_ANY_BLOCK_HEAD = re.compile(
    r"(?<![A-Za-z0-9_])([A-Za-z0-9_]+)[ \t\r\n]*=[ \t\r\n]*\{")


def indent_width(raw_line):
    """Number of leading whitespace columns (tab counts as 1 here; only used
    for relative nesting comparisons, so absolute width does not matter)."""
    return len(raw_line) - len(raw_line.lstrip(' \t'))


def dedent_lines(lines):
    """Strip the common leading-whitespace prefix from a block of lines."""
    indents = [indent_width(l) for l in lines if l.strip()]
    if not indents:
        return [l.strip() for l in lines]
    base = min(indents)
    return [l[base:] if l.strip() else '' for l in lines]


# =============================================================================
# STRUCTURE SCANNING
# =============================================================================


def skip_string(text, i):
    """`i` points at the opening quote; return index just past the closing quote.

    Clausewitz strings do NOT use backslash escaping - a backslash is a literal
    path separator (e.g. "gfx\\interface\\x.dds"), so a string ending in \\" still
    closes at that quote. Treating \\" as an escaped quote would swallow the
    closing quote, run the "string" to end-of-file, and unbalance every brace
    after it.
    """
    i += 1
    n = len(text)
    while i < n:
        if text[i] == '"':
            return i + 1
        i += 1
    return i  # unterminated; treat rest as string


def skip_comment(text, i):
    """`i` points at '#'; return index of the newline (or end)."""
    n = len(text)
    while i < n and text[i] != '\n':
        i += 1
    return i


def iter_struct(text, start=0, end=None):
    """Yield (pos, char, after) for every structural element of text[start:end]:
    each '{' and '}' outside comments and strings, and each comment ('#') and
    string ('"') as one element. `after` is the index just past the element;
    a comment or string that starts before `end` may run past it.

    Jumps between structural characters with a regex instead of scanning every
    character, since script text is mostly plain words.
    """
    end = len(text) if end is None else end
    search = _STRUCT_CHAR.search
    i = start
    while i < end:
        m = search(text, i, end)
        if not m:
            return
        p = m.start()
        c = text[p]
        if c == '#':
            after = skip_comment(text, p)
        elif c == '"':
            after = skip_string(text, p)
        else:
            after = p + 1
        yield p, c, after
        i = after


def match_closing_brace(text, open_pos):
    """`open_pos` is the index just AFTER a '{'. Return the index of its
    matching '}', skipping nested braces, strings and comments."""
    depth = 1
    for p, c, _ in iter_struct(text, open_pos):
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return p
    raise ValueError("Unbalanced braces: no matching '}' found")


def iter_depth0(text, pattern, start, end):
    """Yield (match, close_pos) for every match of the compiled `pattern` that
    starts at brace depth 0 of text[start:end], outside comments and strings.

    A match that ends with '{' opens a block: close_pos is its matching '}' and
    the scan resumes after it, so the block's insides are never matched. For
    any other match close_pos is None.

    A regex locates the candidates; between the cursor and each candidate only
    structural elements are inspected to keep the depth, so the cost is one
    pass over the structure instead of one per character.
    """
    i = start
    depth = 0
    while i < end:
        m = pattern.search(text, i, end)
        if not m:
            return
        # Track the depth up to the candidate. A comment or string that starts
        # before it and runs past its start hides it: resume after that.
        resume = None
        for _, c, after in iter_struct(text, i, m.start()):
            if c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
            elif after > m.start():
                resume = after
                break
        if resume is not None:
            i = resume
            continue

        opens = m.group().endswith('{')
        if depth == 0:
            if opens:
                close_pos = match_closing_brace(text, m.end())
                yield m, close_pos
                i = close_pos + 1
            else:
                yield m, None
                i = m.end()
        else:
            if opens:
                depth += 1
            i = m.end()


def iter_named_blocks(text, name, start, end):
    """Yield (open_pos, close_pos) for every direct-child block `name = { ... }`
    at brace depth 0 within text[start:end]. open_pos is just AFTER '{',
    close_pos is the matching '}'."""
    head = re.compile(r"\b" + re.escape(name) + r"\b[ \t\r\n]*=[ \t\r\n]*\{")
    for m, close_pos in iter_depth0(text, head, start, end):
        yield m.end(), close_pos


def iter_top_level_blocks(text):
    """Yield (name, open_pos, close_pos) for every `name = { ... }` block at
    the top level of the file."""
    for m, close_pos in iter_depth0(text, _ANY_BLOCK_HEAD, 0, len(text)):
        yield m.group(1), m.end(), close_pos


# =============================================================================
# LINE CONTEXT AND TEXT EDITS
# =============================================================================


def in_comment_or_string(text, line_start, start):
    """True if position `start` lies inside a comment or string on its line."""
    inq = False
    i = line_start
    while i < start:
        ch = text[i]
        if ch == '"':
            inq = not inq
        elif ch == '#' and not inq:
            return True
        i += 1
    return inq


def apply_edits(text, edits):
    """Apply (start, end, replacement) edits to `text`; an insertion has
    start == end. Edits must not overlap. They are applied from the last start
    to the first, so the offsets of the edits not yet applied stay valid;
    edits with the same start keep their list order (stable sort)."""
    for start, end, replacement in sorted(edits, key=lambda e: e[0], reverse=True):
        text = text[:start] + replacement + text[end:]
    return text
