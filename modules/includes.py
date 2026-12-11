"""Include orchestration: turn an .include file + vanilla text into spliced
output. The heavy lifting lives in paradox_text / include_parser / navigation /
splicing; this module wires them together.

Public entry point: transpile_include_source (used by the compiler).
"""
import re

from modules.include_parser import parse_include
from modules.navigation import (
    find_injection_point, _VanillaIndex, resolve_block_span, resolve_child_span,
    _selector_repr,
)
from modules.paradox_text import dedent_lines
from modules.splicing import (
    expand_single_line_blocks_multi, _normalize_flat_aborts,
    reindent_fragment, splice_injections, normalize_eof_braces,
    closing_brace_alone, block_name_start, block_edit,
)


def _render_local_hsl(items, indent=0):
    """Render a node's *local* content (leaves + created sub-blocks) back into
    HSL source lines, ready to feed to `compile_fragment`.

    Created sub-blocks become plain `name:` headers (the '+' is only meaningful
    at the navigate/create boundary; everything below a create is created).
    Contiguous leaf runs are dedented as a unit so nested HSL (if/for bodies)
    keeps its shape, then re-indented to the current level."""
    out = []
    pad = '  ' * indent
    i = 0
    n = len(items)
    while i < n:
        it = items[i]
        if isinstance(it, tuple):                      # leaf run
            run = []
            while i < n and isinstance(items[i], tuple):
                run.append(items[i][1])
                i += 1
            for dl in dedent_lines(run):
                out.append(pad + dl if dl else '')
        else:                                          # created sub-block
            out.append(f"{pad}{it.name}:")
            out.extend(_render_local_hsl(it.items, indent + 1))
            i += 1
    return out


def _resolve_nav(vanilla_text, nav_path, index):
    """Where to inject for a navigate path.

    Empty path => file scope. File-scope content (e.g. top-level `@CONSTANT = N`
    declarations) is injected at the START of the file, since HoI4 constants read
    best when declared up top. The third return value is a placement flag:
      'leading'  - prepend a newline before the fragment (join onto prior text);
      'trailing' - append a newline after the fragment (separate it from the text
                   that follows, used for the start-of-file case);
      None       - no extra newline needed."""
    if not nav_path:
        # Inject at column 0, before all existing content.
        return 0, '', 'trailing'
    insert_pos, content_indent = find_injection_point(vanilla_text, nav_path, index)
    return insert_pos, content_indent, None


def _collect(node, nav_path, vanilla_text, compile_fragment, injections, index):
    """Walk navigate nodes; at each, inject all local content (direct leaves +
    created sub-blocks) as one fragment, then recurse into navigate children."""
    local = []
    nav_children = []
    for it in node.items:
        if isinstance(it, tuple) or it.create:
            local.append(it)
        elif it.remove:
            continue
        else:
            nav_children.append(it)

    if local:
        insert_pos, content_indent, nl = _resolve_nav(vanilla_text, nav_path, index)
        fragment = compile_fragment(_render_local_hsl(local))
        reindented = reindent_fragment(fragment, content_indent)
        if nl == 'leading':
            reindented = '\n' + reindented
        elif nl == 'trailing':
            reindented = reindented + '\n'
        injections.append((insert_pos, reindented))

    for child in nav_children:
        _collect(child, nav_path + [(child.name, child.selector)],
                 vanilla_text, compile_fragment, injections, index)


def _collect_injection_paths(node, nav_path, acc):
    """Navigate paths of the blocks that receive injected content (a node with
    direct leaves or created sub-blocks). File scope has no block, so it is
    skipped."""
    if nav_path and any(isinstance(it, tuple) or it.create for it in node.items):
        acc.append(list(nav_path))
    for it in node.items:
        if isinstance(it, tuple) or it.create or it.remove:
            continue
        _collect_injection_paths(it, nav_path + [(it.name, it.selector)], acc)


def expand_injection_targets(text, paths):
    """Make every injection target ready: its closing brace must stand alone on
    its line (see splicing.block_edit).

    The name pass in splicing.py skips some blocks, for example a block that
    follows another '{' on its line, so they can still be single-line here, or
    multi-line with the brace after text. Each round finds the targets that are
    not ready, edits them, and re-indexes, because every edit moves the offsets
    after it. Within one round an edit never overlaps another: a reflowed block
    already covers the blocks nested in it, and those are handled in a later
    round if they still need it.

    Returns (text, index): the index is built over the returned text, so the
    caller can reuse it."""
    while True:
        index = _VanillaIndex(text)
        found = {}
        for path in paths:
            name = path[-1][0]
            open_pos, close_pos = resolve_block_span(index, path)
            if not closing_brace_alone(text, close_pos):
                found[(open_pos, close_pos)] = name
        if not found:
            return text, index
        edits = []
        covered = 0
        for (open_pos, close_pos), name in sorted(found.items()):
            if open_pos < covered:
                continue
            name_start = block_name_start(text, open_pos, name)
            edit = block_edit(text, name_start, open_pos, close_pos, name)
            if edit is None:
                continue
            edits.append(edit)
            if '\n' not in text[open_pos:close_pos]:
                covered = close_pos + 1
        for s, e, rep in sorted(edits, key=lambda t: t[0], reverse=True):
            text = text[:s] + rep + text[e:]


def _collect_nav_names(node, acc):
    for it in node.items:
        if isinstance(it, tuple) or it.create or it.remove:
            continue
        acc.add(it.name)
        _collect_nav_names(it, acc)


def _collect_remove_names(node, acc):
    """Names of blocks targeted by `-name:` removal nodes, so single-line
    `name = { ... }` occurrences get expanded into multi-line blocks and can be
    located by the brace scanner."""
    for it in node.items:
        if isinstance(it, tuple):
            continue
        if it.remove:
            acc.add(it.name)
        _collect_remove_names(it, acc)


def _collect_removals(node, nav_path, acc):
    """Gather (parent_nav_path, name, selector) for every `-name:` node."""
    for it in node.items:
        if isinstance(it, tuple):
            continue
        if it.remove:
            acc.append((list(nav_path), it.name, it.selector))
        elif not it.create:
            _collect_removals(it, nav_path + [(it.name, it.selector)], acc)


def _block_head(name):
    return re.compile(r"\b" + re.escape(name) + r"[ \t]*=[ \t]*\{")


def _removal_span(text, name, child_open, child_close):
    """(start, end) of the text that removes the block `name = { ... }`.
    `child_open` is the index just after its '{' and `child_close` the index of
    its matching '}'.

    A block that starts its line is removed with its whole line(s), so the
    deleted block leaves no dangling blank line. When other text shares the
    line (`cost = 75 name = { ... }`), only the block is cut and that text stays.
    """
    line_start = text.rfind('\n', 0, child_open) + 1
    end = child_close + 1
    while end < len(text) and text[end] in ' \t\r':
        end += 1
    heads = [m for m in _block_head(name).finditer(text, line_start, child_open)
             if m.end() == child_open]
    if not heads or text[line_start:heads[-1].start()].strip() == '':
        if end < len(text) and text[end] == '\n':
            end += 1
        return line_start, end
    start = heads[-1].start()
    if end < len(text) and text[end] != '\n':
        return start, end                   # text follows: keep its separation
    while start > line_start and text[start - 1] in ' \t':
        start -= 1                          # nothing follows: drop the gap too
    return start, end


def _removal_spans(vanilla_text, index, removals):
    """Turn removal requests into (start, end) text spans to delete. See
    _removal_span for the exact extent of each span."""
    spans = []
    for nav_path, name, selector in removals:
        parent_open, parent_close = resolve_block_span(index, nav_path)
        child_open, child_close = resolve_child_span(
            index, name, selector, parent_open, parent_close)
        start, end = _removal_span(vanilla_text, name, child_open, child_close)
        spans.append((start, end, _selector_repr(name, selector)))
    # Deleting the same or nested text twice would cut into unrelated blocks.
    spans.sort()
    for (_, a_end, a_name), (b_start, _, b_name) in zip(spans, spans[1:]):
        if b_start < a_end:
            raise ValueError(
                f"Removals '-{a_name}:' and '-{b_name}:' target the same or "
                f"overlapping block. Use index selectors (-name[0]:, -name[1]:) "
                f"to remove several blocks with one name.")
    return [(s, e) for s, e, _ in spans]


def _apply_removals(text, spans):
    for start, end in sorted(spans, key=lambda t: t[0], reverse=True):
        text = text[:start] + text[end:]
    return text


def transpile_include_source(vanilla_text, include_source, compile_fragment):
    """
    Core, dependency-free transform.

      vanilla_text     - raw text of the original .txt
      include_source   - raw text of the .include file
      compile_fragment - callable(list[str]) -> str
                         (HSL source lines -> HoI4 code, '\\t' indented,
                          starting at column 0, no trailing newline)

    Returns the new .txt text.
    """
    # Some vanilla/mod files omit their final top-level '}' (the engine auto-
    # closes at EOF); restore it so strict brace-matching can splice the delta.
    vanilla_text = normalize_eof_braces(vanilla_text)

    root = parse_include(include_source)

    nav_names = set()
    _collect_nav_names(root, nav_names)
    remove_names = set()
    _collect_remove_names(root, remove_names)
    vanilla_text = expand_single_line_blocks_multi(
        vanilla_text, nav_names | remove_names)

    # If the include navigates into an abort block, flat aborts must be wrapped
    # in OR so the abort:/OR: path resolves.
    if "abort" in nav_names:
        vanilla_text = _normalize_flat_aborts(vanilla_text)

    # Injection targets the name pass did not reach are expanded here, before
    # the index is built, so every offset below refers to the final text.
    injection_paths = []
    _collect_injection_paths(root, [], injection_paths)
    vanilla_text, index = expand_injection_targets(vanilla_text, injection_paths)

    # `-name:` removals run before injections: they change the text, so the
    # injection pass re-indexes afterwards.
    removals = []
    _collect_removals(root, [], removals)
    if removals:
        vanilla_text = _apply_removals(
            vanilla_text, _removal_spans(vanilla_text, index, removals))
        index = _VanillaIndex(vanilla_text)

    injections = []
    _collect(root, [], vanilla_text, compile_fragment, injections, index)
    return splice_injections(vanilla_text, injections)
