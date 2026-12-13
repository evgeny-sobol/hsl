from modules.ast_nodes import assign_node, block_node, block_items, is_node, unwrap_tag

# The engine's short check_variable form only understands =, > and <. The
# remaining operators need the long form with an explicit `compare` type
# (see check_variable in triggers_documentation).
_COMPARE_TYPES = {
    ">=": "greater_than_or_equals",
    "<=": "less_than_or_equals",
    "!=": "not_equals",
}


class ConditionsMixin:
    # Spread a top-level conjunction into bare sibling triggers.
    # In Clausewitz scripting, triggers listed side by side inside a block
    # (limit, root effect, etc.) are already implicitly AND-ed, so the
    # outermost AND = { ... } wrapper is redundant. A nested AND inside an OR
    # must stay, otherwise its children would become OR siblings - so we only
    # ever unwrap ONE outermost level, and only at the point a condition is
    # placed into such a block (the limit builders).
    def unwrap_top_and(self, condition):
        if (is_node(condition, "ASSIGN") and condition[1] == "AND"
                and is_node(condition[3], "BLOCK")):
            return list(block_items(condition[3]))
        return [condition]

    # An `or` chain: a single branch passes through, several become OR = { }.
    def condition(self, items):
        # Drop the `or` tokens; fold a macro expansion (a list of statements)
        # used as one branch into a single node.
        branches = [self._fold_macro(x) for x in items if x != "or"]
        if len(branches) == 1:
            return branches[0]
        return assign_node("OR", block_node(branches))

    # An `and` chain: a single condition passes through, several become
    # AND = { }.
    def conj_element(self, items):
        conditions = []
        for x in items:
            if x == "and":
                continue
            # A macro call expands to a list of statements; inside an AND chain
            # its statements are spliced in as plain sibling triggers.
            if isinstance(x, list):
                conditions.extend(x)
            else:
                conditions.append(x)

        if len(conditions) == 1:
            return conditions[0]
        return assign_node("AND", block_node(conditions))

    # A macro call expands to a LIST of statements. Used as one condition atom
    # it means "all of them hold" -> fold into an implicit AND (or the bare
    # statement when the macro body is a single line). Non-macro nodes pass through.
    def _fold_macro(self, node):
        if isinstance(node, list):
            if len(node) == 1:
                return node[0]
            return assign_node("AND", block_node(node))
        return node

    # `not <condition>` -> NOT = { ... }
    def logical_not(self, items):
        # items[1] is the condition after `not`. Fold a macro expansion first,
        # so `not $macro()` becomes NOT of the whole conjunction rather than a
        # NOR over its statements.
        condition_ast = self._fold_macro(items[1])

        # A bare word (e.g. `is_major`) is the trigger `is_major = yes`.
        if isinstance(condition_ast, str):
            condition_ast = assign_node(condition_ast, "yes")

        return assign_node("NOT", block_node([condition_ast]))

    # `left op right` as a trigger.
    def var_check(self, items):
        left, op, right = items
        op = str(op)

        # HoI4 has no inline value-block in a comparison: the game rejects
        # `check_variable = { { value = ... } < 12 }`.
        self._reject_expr(left, "if ", f" {op} {self._expr_to_str(right)}")
        self._reject_expr(right, f"if {self._expr_to_str(left)} {op} ", "")

        # A country tag on the right is a plain Clausewitz trigger
        # (`original_tag = GER`), not a check_variable.
        if is_node(right, "COUNTRY_TAG"):
            return self._tag_test(left, op, right[1])

        left = unwrap_tag(left)
        if op == "==":
            op = "="

        cmp_type = _COMPARE_TYPES.get(op)
        if cmp_type is not None:
            return ("RAW_INLINE", "check_variable",
                    f"var={left} value={right} compare={cmp_type}")

        return assign_node("check_variable", block_node([assign_node(left, right, op)]))

    @staticmethod
    def _tag_test(trigger, op, tag):
        """`trigger == $TAG` -> `trigger = TAG`; `!=` wraps it in NOT. A country
        tag has no order, so <, >, <= and >= are errors."""
        test = assign_node(trigger, tag)
        if op == "==":
            return test
        if op == "!=":
            return assign_node("NOT", block_node([test]))
        raise ValueError(
            f"'{trigger} {op} ${tag}': a country tag can only be compared with "
            f"'==' or '!='.")

    # NULL CHECK: var == null  /  var != null
    #   x == null  ==>  NOT = { has_variable = x }
    #   x != null  ==>  has_variable = x
    def null_check(self, items):
        left = items[0]
        op_str = str(items[1])

        has_var = assign_node("has_variable", left)

        if op_str == "==":
            return assign_node("NOT", block_node([has_var]))
        elif op_str == "!=":
            return has_var

        raise ValueError(f"Operator '{op_str}' is not valid with null; use '==' or '!='.")

    # ARRAY EXISTENCE CHECK: arr[] == null  /  arr[] != null
    #   arr[] == null  ==>  check_variable = { arr^num = 0 }   (empty)
    #   arr[] != null  ==>  check_variable = { arr^num > 0 }   (has elements)
    def array_null_check(self, items):
        arr = str(items[0])
        op_str = str(items[1])
        count = f"{arr}^num"

        if op_str == "==":
            return assign_node("check_variable", block_node([assign_node(count, 0)]))
        elif op_str == "!=":
            return assign_node("check_variable", block_node([assign_node(count, 0, ">")]))

        raise ValueError(
            f"Operator '{op_str}' is not valid for an array null-check; use '==' or '!='."
        )

    # `val in arr[]` -> is_in_array = { arr = val }
    def array_check(self, items):
        val = unwrap_tag(items[0])
        arr_name = str(items[1])  # the array name; Lark drops the brackets
        return assign_node("is_in_array", block_node([assign_node(arr_name, val)]))

    # `val not in arr[]` -> NOT = { is_in_array = { arr = val } }
    def array_not_check(self, items):
        # items[1] is the `not` token.
        return assign_node("NOT", block_node([self.array_check([items[0], items[2]])]))
