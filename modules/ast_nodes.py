"""Shapes of the HSL abstract syntax tree, in one place.

The transformer builds the tree from plain tuples tagged by their first
element, and the code generator renders it. Build and inspect nodes through
these helpers instead of indexing tuples by hand:

    ("ASSIGN", left, op, right)   one `left op right` line; right may be a BLOCK
    ("BLOCK", items, scope_var)   a `{ ... }` body; scope_var is the loop
                                  variable a scope loop binds, or None
    ("COUNTRY_TAG", tag)          a `$TAG` value
    ("MATH", op, left, right)     a binary arithmetic operation
    ("MATHFN", name, args)        a math builtin call
    ("RAW_INLINE", name, body)    `name = { body }` on one line, verbatim
    ("RAW_ASSIGN", left, op, r)   `left op r`, verbatim
    ("RAW_BARE", token)           one verbatim token on its own line
    ("COMMENT", text)             a comment line

A statement list may also hold nested lists (a macro expansion, a `match`);
the code generator flattens them.
"""


def assign_node(left, right, op="="):
    """`left op right`."""
    return ("ASSIGN", left, op, right)


def block_node(items, scope_var=None):
    """A `{ ... }` body. Every BLOCK has all three slots."""
    return ("BLOCK", list(items), scope_var)


def is_node(node, tag):
    """True if `node` is an AST tuple tagged `tag`."""
    return isinstance(node, tuple) and bool(node) and node[0] == tag


def is_block_assign(node, key=None):
    """True for `key = { ... }` (any key when `key` is None)."""
    return (is_node(node, "ASSIGN") and len(node) == 4 and is_node(node[3], "BLOCK")
            and (key is None or node[1] == key))


def block_items(blk):
    return blk[1]


def block_scope(blk):
    return blk[2]


def with_block_items(node, items):
    """The block-assign `node` with its block body replaced by `items`; the
    key, the operator and the block's scope variable are kept."""
    _, left, op, blk = node
    return ("ASSIGN", left, op, block_node(items, block_scope(blk)))


def unwrap_tag(value):
    """A `$TAG` value as its bare tag; any other value unchanged."""
    return value[1] if is_node(value, "COUNTRY_TAG") else value
