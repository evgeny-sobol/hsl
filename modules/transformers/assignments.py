from modules.ast_nodes import assign_node, unwrap_tag

# Operator -> the persistent engine command; _variable_effect switches to the
# temp variant for a temp variable.
_MATH_ASSIGN_CMDS = {
    "+=": "add_to_variable",
    "-=": "subtract_from_variable",
    "*=": "multiply_variable",
    "/=": "divide_variable",
}
_INC_DEC_CMDS = {
    "++": "add_to_variable",
    "--": "subtract_from_variable",
}


def _leaf_names(v):
    """Every string leaf of a value (a scalar or an arithmetic tree)."""
    if isinstance(v, str):
        return {v}
    if isinstance(v, (tuple, list)):
        return set().union(*(_leaf_names(x) for x in v)) if v else set()
    return set()


class AssignmentsMixin:
    def assignment(self, items):
        left, op, right = items
        return assign_node(left, right, str(op))

    # x = 10  ==>  set_[temp_]variable = { x = 10 }
    # Temp is the default; a leading '&' (e.g. &x) marks a persistent variable.
    # The '&' marker is stripped from the emitted name.
    def short_assign(self, items):
        var_name = self._check_var_name(str(items[0]))
        # A country tag reaches the RHS as ("COUNTRY_TAG", tag); emit the bare tag.
        return self._variable_effect("set_variable", var_name, unwrap_tag(items[2]))

    # a, b, c = 1, 2, 3  ->  three separate set_[temp_]variable statements, each
    # by its own '&' marker. The EQUAL_OP token splits targets from values.
    # The statements run in order, so a value may not read a target assigned
    # earlier in the same line (`a, b = b, a` would set both to b).
    def tuple_assign(self, items):
        split = next(i for i, it in enumerate(items)
                     if hasattr(it, "type") and it.type == "EQUAL_OP")
        targets = items[:split]
        values  = items[split + 1:]
        if len(targets) != len(values):
            raise ValueError(
                f"Tuple assignment mismatch: {len(targets)} targets but "
                f"{len(values)} values.")
        out = []
        assigned = set()
        for tgt, val in zip(targets, values):
            val = unwrap_tag(val)
            name = self._check_var_name(str(tgt))
            reused = assigned & {self._strip_persist(n) for n in _leaf_names(val)}
            if reused:
                raise ValueError(
                    f"Tuple assignment reads '{sorted(reused)[0]}' after it was "
                    f"already reassigned in the same line; HSL assigns left to "
                    f"right, so a swap like 'a, b = b, a' does not work. Use a "
                    f"temp variable: 't = a', 'a = b', 'b = t'.")
            assigned.add(self._strip_persist(name))
            out.append(self._variable_effect("set_variable", name, val))
        return out

    # x = null  ==>  clear_variable = x
    # HoI4 has no clear_temp_variable, so clearing a temp (the default) is an
    # error; only a persistent '&'-marked variable can be cleared.
    def clear_var(self, items):
        var_name = self._check_var_name(str(items[0]))
        if self._var_is_temp(var_name):
            raise ValueError(
                f"Cannot clear temp variable '{var_name}': "
                f"HoI4 has no 'clear_temp_variable' command, and variables are "
                f"temp by default. Temp variables drop automatically at the end "
                f"of their effect scope. (Mark it persistent with '&' if needed.)"
            )
        return assign_node("clear_variable", self._strip_persist(var_name))

    # x += v  ==>  add_to_[temp_]variable = { x = v }, and so on.
    def math_assign(self, items):
        var_name = self._check_var_name(str(items[0]))
        return self._variable_effect(_MATH_ASSIGN_CMDS[str(items[1])], var_name,
                                     unwrap_tag(items[2]))

    # x++ / x--  ==>  add_to_[temp_]variable / subtract_from_... = { x = 1 }
    def inc_dec(self, items):
        var_name = self._check_var_name(str(items[0]))
        return self._variable_effect(_INC_DEC_CMDS[str(items[1])], var_name, 1)
