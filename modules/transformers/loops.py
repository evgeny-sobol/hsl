from modules.ast_nodes import assign_node, block_node, block_items


class LoopsMixin:
    """Loops: scope iteration (`for c in every_country():`, optionally filtered
    LINQ-style with `.which(cond)`), array iteration (`for v, i in arr[]:`)
    and numeric iteration (`for x in range(...)`)."""

    # Python-style loop head `cty in` -> a SCOPE_DEF marker that binds the loop
    # variable so resolve_scopes can map it to THIS/PREV downstream.
    def loop_binding(self, items):
        return ("SCOPE_DEF", str(items[0]))

    def linq_statement(self, items):
        # The surface forms (with or without `cty in`, with or without
        # `.which()`) deliver the same set of parts. Classify by type instead
        # of position: the scope name is the only non-tuple item, the loop
        # variable arrives as a SCOPE_DEF tuple, the block as a BLOCK tuple,
        # and the optional .which() condition is any other tuple.
        scope_name = None
        condition = None
        scope_var = None
        block_ast = None

        for it in items:
            if isinstance(it, tuple):
                tag = it[0]
                if tag == "SCOPE_DEF":
                    scope_var = it[1]
                elif tag == "BLOCK":
                    block_ast = it
                else:
                    condition = it
            else:
                scope_name = str(it)

        new_block_items = []
        if condition:
            new_block_items.append(
                assign_node("limit", block_node(self.unwrap_top_and(condition))))
        new_block_items += block_items(block_ast)

        # The block carries scope_var so resolve_scopes can map it to THIS/PREV.
        return assign_node(scope_name, block_node(new_block_items, scope_var))

    # Array iteration: for value, index in array_name[]:  ->  for_each_loop.
    # `value` and `index` are ordinary variables the engine writes each element
    # into (NOT scope pointers), so no scope_var is bound - the body uses them
    # verbatim and resolve_scopes must leave them alone.
    def array_loop(self, items):
        value = self._check_var_name(str(items[0]))
        index = str(items[1])
        array = str(items[2])

        header = [
            assign_node("array", array),
            assign_node("value", value),
        ]
        # '_' is a throwaway index placeholder - omit the index line entirely.
        if index != "_":
            self._check_var_name(index)
            header.append(assign_node("index", index))

        return self._loop("for_each_loop", header, items[3])

    # Numeric iteration: for x in range(end) / range(start, end) /
    # range(start, end, step)  ->  for_loop_effect.
    # Like array_loop, the loop variable is an ordinary (temp) variable the
    # engine writes each iteration into, NOT a scope pointer.
    # HoI4 defaults: start = 0, add = 1, compare = less_than, so those lines
    # are emitted only when needed. `end` is exclusive, matching Python's
    # range(). The engine keeps looping while `value compare end` holds, so a
    # negative step needs compare = greater_than; the step must therefore be a
    # number literal, whose sign is known at compile time.
    def range_loop(self, items):
        var = self._check_var_name(str(items[0]))
        # items[1] is the RANGE_KW token ("range"); args sit between it and the block.
        args = list(items[2:-1])

        if len(args) == 1:
            start, end, step = None, args[0], None
        elif len(args) == 2:
            start, end, step = args[0], args[1], None
        else:
            start, end, step = args[0], args[1], args[2]

        header = [assign_node("value", var)]
        if start is not None:
            header.append(assign_node("start", start))
        header.append(assign_node("end", end))
        if step is not None:
            if isinstance(step, bool) or not isinstance(step, (int, float)) or step == 0:
                raise ValueError(
                    f"range() step must be a non-zero number literal, got "
                    f"'{self._expr_to_str(step)}': the loop direction is fixed "
                    f"at compile time. Use a while loop for a variable step.")
            if step < 0:
                header.append(assign_node("compare", "greater_than"))
            header.append(assign_node("add", step))

        return self._loop("for_loop_effect", header, items[-1])
