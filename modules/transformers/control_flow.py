from modules.ast_nodes import assign_node, block_node, block_items, block_scope


class ControlFlowMixin:
    def _limited_block(self, key, condition, block_ast):
        """`key = { limit = { condition } body }`: the shape of if / else_if.
        A top-level AND is spread into the limit (its triggers are AND-ed)."""
        limit = assign_node("limit", block_node(self.unwrap_top_and(condition)))
        return assign_node(key, block_node([limit] + block_items(block_ast),
                                           block_scope(block_ast)))

    def if_statement(self, items):
        # items: [condition, block]; the block is always last.
        return self._limited_block("if", items[0], items[-1])

    def elif_statement(self, items):
        # HoI4 spells elif as else_if.
        return self._limited_block("else_if", items[0], items[-1])

    def else_statement(self, items):
        # An else needs no limit: its block is the body as written.
        return assign_node("else", items[-1])

    # `while cond:` -> while_loop_effect: the condition becomes the limit, the
    # body follows it, and `break` works as in the for-loops.
    def while_statement(self, items):
        limit = assign_node("limit", block_node(self.unwrap_top_and(items[0])))
        return self._loop("while_loop_effect", [limit], items[-1])

    # --- match / case ---------------------------------------------------
    # `match subj:` + `case a | b:` arms -> if / else_if / else chain.
    # Sugar only: each arm compares subj against its patterns with the same
    # trigger `subj == pattern` produces, OR-ing several patterns.
    def case_patterns(self, items):
        # Drop the '|' separator tokens; keep the pattern values in order.
        return ("CASE_PATTERNS", [x for x in items if str(x) != "|"])

    def case_clause(self, items):
        patterns = items[0][1]
        body = [x for x in items[1:] if x is not None]
        return ("CASE_CLAUSE", patterns, body)

    @staticmethod
    def _is_default_case(patterns):
        return len(patterns) == 1 and str(patterns[0]) == "_"

    def match_statement(self, items):
        subject = items[0]
        clauses = [x for x in items[1:]
                   if isinstance(x, tuple) and x and x[0] == "CASE_CLAUSE"]

        out = []
        emitted_test = False   # has a real (non-default) arm been emitted yet?
        for patterns, body in ((c[1], c[2]) for c in clauses):
            if self._is_default_case(patterns):
                # `case _:` -> else. Without a preceding test there is nothing to
                # fall through from, so emit the body bare instead of a stray else.
                if emitted_test:
                    out.append(assign_node("else", block_node(body)))
                else:
                    out.extend(body)
                continue

            tests = [self.var_check([subject, "==", p]) for p in patterns]
            cond = tests[0] if len(tests) == 1 else assign_node("OR", block_node(tests))
            limit = assign_node("limit", block_node([cond]))

            key = "else_if" if emitted_test else "if"
            out.append(assign_node(key, block_node([limit] + body)))
            emitted_test = True

        return out
