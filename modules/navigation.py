"""Resolving .include addresses against the vanilla text: block selectors,
direct-scalar reads, the VanillaIndex cache, and injection-point lookup.
"""
import re

from modules.paradox_text import iter_depth0, iter_named_blocks, skip_string


def _read_direct_scalar(text, open_pos, close_pos, key):
    """Return the scalar value string of the first `key = <scalar>` found at
    brace depth 0 directly inside the block, or None. Block-valued keys
    (`key = { ... }`) are skipped, so we never match on a nested key."""
    # The lookahead takes the first non-space character after '=': a '{' there
    # means a block value, which this pattern never matches.
    head = re.compile(r"\b" + re.escape(key) + r"\b[ \t\r\n]*=[ \t\r\n]*(?=[^\s{])")
    for m, _ in iter_depth0(text, head, open_pos, close_pos):
        j = m.end()
        if text[j] == '"':
            return text[j:skip_string(text, j)]
        k = j
        while k < close_pos and text[k] not in ' \t\r\n}#':
            k += 1
        return text[j:k]
    return None


def _norm_value(v):
    return v.strip().strip('"')


class VanillaIndex:
    """Per-file memoized view over the vanilla text.

    Enumerating a block's direct children and reading their scalar keys are the
    hot operations when an .include addresses hundreds of siblings by attribute
    (e.g. 320 `focus[id = ...]` under one `focus_tree`). Without caching, every
    lookup re-scans the whole block, which is O(injections * file). The index
    scans each (parent-span, name) exactly once and answers by-attribute lookups
    from a {value: block} map, collapsing that to O(file + injections)."""

    __slots__ = ('text', '_blocks', '_attr')

    def __init__(self, text):
        self.text = text
        self._blocks = {}   # (start, end, name)      -> list[(open, close)]
        self._attr = {}     # (start, end, name, key)  -> {norm_value: (open, close)}

    def named_blocks(self, name, start, end):
        key = (start, end, name)
        cached = self._blocks.get(key)
        if cached is None:
            cached = list(iter_named_blocks(self.text, name, start, end))
            self._blocks[key] = cached
        return cached

    def attr_map(self, name, attr_key, start, end):
        ck = (start, end, name, attr_key)
        m = self._attr.get(ck)
        if m is None:
            m = {}
            for (op, cl) in self.named_blocks(name, start, end):
                val = _read_direct_scalar(self.text, op, cl, attr_key)
                if val is not None:
                    # First occurrence wins, matching the linear-scan semantics.
                    m.setdefault(_norm_value(val), (op, cl))
            self._attr[ck] = m
        return m


# =============================================================================
# SELECTORS  (the `[...]` part of an .include header)
# =============================================================================


class IndexSelector:
    """`name[N]`: the N-th block with that name (0-based)."""
    __slots__ = ('n',)

    def __init__(self, n):
        self.n = n

    def pick(self, index, name, start, end):
        blocks = index.named_blocks(name, start, end)
        return blocks[self.n] if 0 <= self.n < len(blocks) else None

    def render(self, name):
        return f"{name}[{self.n}]"


class AttrSelector:
    """`name[key = value]`: the first block with that name whose direct
    scalar `key` equals value (quotes ignored)."""
    __slots__ = ('key', 'value')

    def __init__(self, key, value):
        self.key = key
        self.value = value

    def pick(self, index, name, start, end):
        return index.attr_map(name, self.key, start, end).get(_norm_value(self.value))

    def render(self, name):
        return f"{name}[{self.key} = {self.value}]"


def _resolve_segment(index, name, selector, start, end):
    """Pick the target child block for one path segment. Without a selector
    that is the first `name` block. Returns (open_pos, close_pos) or None."""
    if selector is not None:
        return selector.pick(index, name, start, end)
    blocks = index.named_blocks(name, start, end)
    return blocks[0] if blocks else None


def selector_repr(name, selector):
    return name if selector is None else selector.render(name)


def resolve_block_span(index, path):
    """Resolve a navigate path to (open_pos, close_pos) of the target block,
    both as absolute offsets into `index.text`. An empty path resolves to the
    whole file. Raises KeyError when a segment does not resolve."""
    start, end = 0, len(index.text)
    for (name, selector) in path:
        res = _resolve_segment(index, name, selector, start, end)
        if res is None:
            raise KeyError(
                f"Block path segment '{selector_repr(name, selector)}' not found")
        start, end = res
    return start, end


def resolve_child_span(index, name, selector, start, end):
    """(open_pos, close_pos) of the first direct-child block `name[selector]`
    inside text[start:end]. Raises KeyError when it does not resolve."""
    res = _resolve_segment(index, name, selector, start, end)
    if res is None:
        raise KeyError(
            f"Block to remove '{selector_repr(name, selector)}' not found")
    return res


def find_injection_point(text, path, index=None):
    """
    Resolve an address `path` (list/tuple of (name, selector)) inside `text`.

    `index` is an optional VanillaIndex over `text`; pass a shared one when
    resolving many paths in the same file so block enumerations are reused.

    Return (insert_pos, content_indent):
      * insert_pos      - index at the START of the line that holds the target
                          block's closing '}'. Inject text here; the existing
                          '}' line stays intact below it.
      * content_indent  - the whitespace string each injected line should start
                          with (one level deeper than the block's brace).
    """
    if index is None:
        index = VanillaIndex(text)

    _, close_pos = resolve_block_span(index, path)

    line_start = text.rfind('\n', 0, close_pos) + 1
    prefix = text[line_start:close_pos]

    if prefix.strip() != '':
        # Every block an .include injects into is made ready before indexing
        # (see includes.expand_injection_targets), so its closing '}' is alone
        # on its line. Reaching this means that pass missed the block: a
        # compiler bug, not something the mod author has to fix in the source.
        raise ValueError(
            f"Internal error: block '{path[-1][0]}' was not expanded before "
            f"injection (its closing brace shares a line with other text).")

    brace_indent = prefix            # the whitespace before '}'
    content_indent = brace_indent + '\t'
    return line_start, content_indent
