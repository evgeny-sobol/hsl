"""Parsing of .include files into a Node tree (selectors + payload lines)."""
import re
from modules.navigation import AttrSelector, IndexSelector
from modules.paradox_text import indent_width

_HEADER_RE = re.compile(r'^([+-]?)([A-Za-z_][A-Za-z0-9_-]*)(?:\[([^\]]+)\])?:\s*$')
# NOTE: names carry '-' because Paradox ids contain hyphens
# (AUS_arthur_seyss-inquart, AST_vickers-ruwolt_organization_idea).
_ATTR_RE = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*)\s*={1,2}\s*(.+)$')
# An HSL `if` / `elif` line: an `else:` at the same column continues its chain.
_CHAIN_HEAD_RE = re.compile(r'^(if|elif)\b.*:\s*$')


def _parse_selector(raw):
    """Parse the bracket body of a header into a selector, or None."""
    if raw is None:
        return None
    raw = raw.strip()
    if raw.isdigit():
        return IndexSelector(int(raw))
    m = _ATTR_RE.match(raw)
    if m:
        return AttrSelector(m.group(1), m.group(2).strip())
    raise ValueError(f"Invalid block selector: [{raw}]")


class Node:
    """A header in the .include tree. `items` is an ordered list whose members
    are either child Nodes or ('leaf', raw_line) tuples, preserving source order
    so leaves and sub-blocks interleave correctly.

    `create` (`+name:`) adds a new child block; `remove` (`-name:`) deletes an
    existing child block of the parent; both false means navigate into an
    existing block and inject the node's payload there."""
    __slots__ = ('name', 'selector', 'create', 'remove', 'col', 'items')

    def __init__(self, name=None, selector=None, create=False, remove=False, col=-1):
        self.name = name
        self.selector = selector
        self.create = create
        self.remove = remove
        self.col = col
        self.items = []


def _continues_hsl_chain(parent, col):
    """True when the last line at column `col` under `parent` is a payload
    `if ...:` or `elif ...:` line, so an `else:` at that column is the HSL
    else of that chain and not a header that navigates into a vanilla
    `else = { ... }` block."""
    for item in reversed(parent.items):
        if isinstance(item, Node):
            if item.col > col:
                continue
            return False
        line_col = indent_width(item[1])
        if line_col > col:
            continue                     # a line of the branch body
        return line_col == col and bool(_CHAIN_HEAD_RE.match(item[1].strip()))
    return False


def parse_include(source):
    """Parse an .include source into a virtual root Node.

    Only `IDENT:` / `+IDENT:` / `-IDENT:` lines are headers (they form the
    tree); every other non-blank, non-comment line is a leaf attached to the
    nearest header whose column is strictly smaller. Leaves keep their raw
    text so their relative indentation (e.g. an `if:` body) survives to
    compilation. The one exception is `else:` right after a payload `if` /
    `elif` line at the same column: that is HSL, so it stays a leaf too."""
    root = Node(col=-1)
    stack = [root]

    for raw in source.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith('#'):
            continue

        col = indent_width(raw)
        # Pop frames at >= this column so the new line attaches to its parent.
        while len(stack) > 1 and stack[-1].col >= col:
            stack.pop()

        m = _HEADER_RE.match(stripped)
        if m and not (m.group(1) == '' and m.group(2) == 'else'
                      and m.group(3) is None
                      and _continues_hsl_chain(stack[-1], col)):
            op = m.group(1)
            node = Node(m.group(2), _parse_selector(m.group(3)),
                        create=op == '+', remove=op == '-', col=col)
            stack[-1].items.append(node)
            stack.append(node)
        else:
            stack[-1].items.append(('leaf', raw))

    return root
