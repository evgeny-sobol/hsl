"""Source preprocessing that runs before the Lark parser: trailing-comment
removal, line continuations and empty-line markers.
"""
import re

# A blank source line becomes this comment so the indenter keeps the block
# structure; the code generator turns it back into an empty line.
EMPTY_LINE_MARKER = '#___EMPTY_LINE___'


def strip_trailing_comment(line):
    """Drop a trailing `# ...` comment from a code line.

    A line that is *only* a comment is left alone: those are real statements
    (the `comment` rule) and survive into the generated script. A '#' inside a
    double-quoted string is not a comment.
    """
    if line.lstrip().startswith('#'):
        return line
    in_str = False
    i = 0
    while i < len(line):
        c = line[i]
        if c == '"' and (i == 0 or line[i - 1] != '\\'):
            in_str = not in_str
        elif c == '#' and not in_str:
            return line[:i].rstrip()
        i += 1
    return line


# ---------------------------------------------------------------------------
# Line continuations
# ---------------------------------------------------------------------------
# Join physical lines into one logical line BEFORE HslIndenter runs, so a
# trailing operator (or explicit backslash) does not produce a spurious _NL
# that ends the statement. Longer suffixes first so '**' wins over '*', etc.
_CONTINUATION_SUFFIXES = (
    '**=', '+=', '-=', '*=', '/=',
    '**', '==', '!=', '<=', '>=',
    '->',
    '+', '-', '*', '/', '%',
    '=', '<', '>',
    ',',
    'and', 'or',
)


def _ends_inside_string(s):
    """True if `s` ends while still inside a double-quoted string."""
    in_str = False
    i = 0
    while i < len(s):
        c = s[i]
        if c == '"' and (i == 0 or s[i - 1] != '\\'):
            in_str = not in_str
        i += 1
    return in_str


def _code_ends_with_continuation(code):
    """True if `code` (comment already stripped) ends with a joinable operator."""
    s = code.rstrip()
    if not s:
        return False
    # Do not treat an unterminated string as a continuation carrier.
    if _ends_inside_string(s):
        return False
    for suf in _CONTINUATION_SUFFIXES:
        if not s.endswith(suf):
            continue
        # '++' / '--' are complete inc/dec statements, not a trailing + or -.
        # Without this guard, `&x++\n&y--` is wrongly glued into one line.
        if suf in ('+', '-') and len(s) >= 2 and s[-2] == suf:
            continue
        if suf.isalpha():
            # Word boundary: 'standard' must not match suffix 'and'.
            before = s[:-len(suf)]
            if before and (before[-1].isalnum() or before[-1] == '_'):
                continue
            return True
        return True
    return False


def join_line_continuations(source_code):
    """Merge physical lines that continue an expression into one logical line.

    Two forms (both Python-flavoured):
      1. Explicit backslash: `expr \\` + newline
      2. Trailing operator:  `expr /`  + newline  (the common HSL case)

    Runs before empty-line markers and before HslIndenter, so the indenter
    never sees a fake indent on the continuation line and never emits _NL
    in the middle of the expression.
    """
    lines = source_code.splitlines()
    if not lines:
        return source_code

    out = []
    buf = lines[0]

    for nxt in lines[1:]:
        # Full-line comments are real statements - never glue onto them.
        if buf.lstrip().startswith('#'):
            out.append(buf)
            buf = nxt
            continue

        code = strip_trailing_comment(buf).rstrip()

        # 1) backslash-continuation (ignore if the '\\' sits inside a string)
        if code.endswith('\\') and not _ends_inside_string(code[:-1]):
            buf = code[:-1].rstrip() + ' ' + nxt.lstrip()
            continue

        # 2) operator-continuation
        if _code_ends_with_continuation(code):
            buf = code + ' ' + nxt.lstrip()
            continue

        out.append(buf)
        buf = nxt

    out.append(buf)
    return '\n'.join(out)


def preserve_empty_lines(source_code):
    """
    Finds all empty lines and inserts a hidden comment into each one,
    copying the indentation level from the next non-empty line.
    This prevents HslIndenter from breaking the block structure.
    """
    # Flatten expression continuations first so Indenter never sees a
    # mid-expression newline (or a bogus indent on the next physical line).
    source_code = join_line_continuations(source_code)

    lines = source_code.splitlines()
    # Trailing comments are stripped before parsing: the grammar only allows a
    # comment as its own statement, and threading an optional comment through
    # every statement rule is far more fragile than removing it here.
    lines = [strip_trailing_comment(l) for l in lines]
    for i in range(len(lines)):
        if lines[i].strip() == '':
            indent = ""
            for j in range(i + 1, len(lines)):
                if lines[j].strip() != '':
                    match = re.match(r'^[ \t]*', lines[j])
                    if match:
                        indent = match.group(0)
                    break
            lines[i] = indent + EMPTY_LINE_MARKER

    # Two empty lines at zero indentation at the end:
    # the first gives HslIndenter a trigger to emit _DEDENT,
    # the second gives the parser a _NL token after _DEDENT
    lines.append('')
    lines.append('')

    return '\n'.join(lines)
