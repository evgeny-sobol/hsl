from modules.ast_nodes import assign_node, block_node, is_node, unwrap_tag


class FunctionsMixin:
    # get_highest_scored_country(scorer, var) -> { scorer var }.
    # Writes into `var`; a temp target (default) uses the _temp effect variant,
    # a persistent ('&') target the plain one.
    def scored_country(self, items):
        scorer = self._strip_persist(str(unwrap_tag(items[0])))
        var_raw = str(unwrap_tag(items[1]))
        eff = self._lifetime_cmd("get_highest_scored_country", var_raw)
        return ("RAW_INLINE", eff,
                f"scorer={scorer} var={self._strip_persist(var_raw)}")

    # get_sorted_scored_countries(scorer, arr[] [, scores[]]) ->
    #   { scorer array scores? }. Both output arrays must share a lifetime
    #   (both temp or both persistent) or they desync; that shared lifetime also
    #   selects the _temp effect variant.
    def sorted_countries(self, items):
        scorer = self._strip_persist(str(unwrap_tag(items[0])))
        arr    = str(items[1])
        scores = str(items[2]) if len(items) > 2 and items[2] is not None else None

        if scores is not None and self._var_is_temp(arr) != self._var_is_temp(scores):
            raise ValueError(
                "get_sorted_scored_countries(): the output array and scores "
                "array must have the same lifetime - either both persistent "
                "('&') or both temp. Mixing them desyncs the parallel arrays."
            )
        eff = self._lifetime_cmd("get_sorted_scored_countries", arr)
        parts = [f"scorer={scorer}", f"array={self._strip_persist(arr)}"]
        if scores is not None:
            parts.append(f"scores={self._strip_persist(scores)}")
        return ("RAW_INLINE", eff, " ".join(parts))

    # trigger(a | b | c) -> OR  = { trigger=a ... }  ("any of")
    # trigger(a & b & c) -> AND = { trigger=a ... }  ("all of")
    # AND is only meaningful for triggers whose value isn't exclusive (e.g.
    # has_idea); for single-valued triggers it's always false.
    def func_any(self, items):
        return self._func_multi(items, "OR", "PIPE_OP")

    def func_all(self, items):
        return self._func_multi(items, "AND", "AMP_OP")

    def _func_multi(self, items, joiner, sep_type):
        name = str(items[0])
        vals = [it for it in items[1:]
                if not (hasattr(it, "type") and it.type == sep_type)]
        clauses = []
        for v in vals:
            v = unwrap_tag(v)
            if self._is_expr(v):
                raise ValueError(
                    f"'{name}(...)': arithmetic expressions can't be used as an "
                    f"'{'any' if joiner == 'OR' else 'all'} of' value; assign it "
                    f"to a variable first.")
            clauses.append(assign_node(name, v))
        return assign_node(joiner, block_node(clauses))

    def func_call(self, items):
        func_name = str(items[0])

        if len(items) < 2 or items[1] is None:
            # Empty parentheses: the standard HoI4 trigger form `name = yes`.
            return assign_node(func_name, "yes")

        arg = items[1]
        # The engine does not accept an inline accumulator value-block where a
        # trigger/effect/MTTH key expects a scalar (e.g. factor(1 + x) breaks
        # focus-tree evaluation).
        self._reject_expr(arg, f"{func_name}(", ")")

        if is_node(arg, "COUNTRY_TAG"):
            arg = arg[1]
        # Map standard true/false to Clausewitz yes/no. Only strings are
        # touched: a non-string arg (an int) must pass through untouched,
        # NOT be str()'d.
        elif arg == "true":
            arg = "yes"
        elif arg == "false":
            arg = "no"

        return assign_node(func_name, arg)

    # var = rand() / var = randf(min, max) / var = randi(min, max) -> engine
    # random effects. rand_assign forwards the LHS as the first arg to rand_call
    # so codegen stays in one place with no extra temp.
    #
    # temp by default, persistent with a leading '&'. The engine range is
    # [min, max); randi makes max INCLUSIVE via max+1 (compile-time for an int
    # literal, else a one-command accumulator temp). randf leaves max as-is.
    # The random block and any max-temp are emitted on one line (RAW_INLINE).
    #
    # rand_call yields a lightweight ("RANDCALL", fname, args) node so the same
    # data can be built either as a standalone statement (by _lift_seq) or, via
    # rand_assign, with the assignment's LHS spliced in as the first argument.
    def rand_call(self, items):
        fname = str(items[0])
        args = [a for a in items[1:] if a is not None]
        return ("RANDCALL", fname, args)

    # Sugar: `var = rand*(args)` -> prepend var as the first argument.
    # items = [var, EQUAL_OP, ("RANDCALL", fname, args)].
    def rand_assign(self, items):
        var = items[0]
        _, fname, args = items[2]
        return self._build_rand(fname, [var] + args)

    def _build_rand(self, fname, args):
        var = self._check_var_name(str(unwrap_tag(args[0])))
        cmd = self._lifetime_cmd("set_variable_to_random", var)
        if fname == "rand":
            if len(args) != 1:
                raise ValueError(f"rand() takes exactly 1 argument, got {len(args)}")
            return assign_node(cmd, self._strip_persist(var))

        if len(args) != 3:
            raise ValueError(f"{fname}() takes exactly 3 arguments (var, min, max), got {len(args)}")
        lo = unwrap_tag(args[1])
        hi = unwrap_tag(args[2])
        # No argument position accepts an inline arithmetic expression (the
        # engine wants scalars/vars here); reject early with a clear message.
        for role, a in (("var", var), ("min", lo), ("max", hi)):
            if self._is_expr(a):
                raise ValueError(
                    f"{fname}(): {role} cannot be an arithmetic expression; "
                    f"assign it to a variable first, then pass that variable.")
        var = self._strip_persist(var)

        pre = []
        # randi makes max INCLUSIVE via max+1; randf leaves it as-is.
        if fname == "randf":
            hi_val = hi
        elif isinstance(hi, int) or (isinstance(hi, str) and self._rand_is_int_literal(hi)):
            hi_val = int(hi) + 1
        else:
            # max is a variable/array ref: compute max+1 in ONE command via an
            # accumulator value-block, rendered inline. Verified in-game
            # (v1.19.2) that set_temp_variable accepts an accumulator block in
            # all contexts, including inside for_loop_effect.
            tmp = f"_hsl_randmax{self._gensym}"
            self._gensym += 1
            acc_body = self._inline_accumulator(self._compile_expr(("MATH", "+", hi, 1)))
            # e.g.  _hsl_randmax0 = { value=_max add=1 }  -- one line, via RAW_INLINE.
            pre.append(("RAW_INLINE", "set_temp_variable", f"{tmp} = {{ {acc_body} }}"))
            hi_val = tmp

        # Compact `key=value` form (no spaces around '='), which these engine
        # effects conventionally use. Rendered on one line via RAW_INLINE.
        parts = [f"var={var}", f"min={lo}", f"max={hi_val}"]
        if fname == "randi":
            parts.append("integer=yes")
        call = ("RAW_INLINE", cmd, " ".join(parts))
        return pre + [call] if pre else call

    def _inline_accumulator(self, items):
        # Render a list of ("ASSIGN", key, "=", value) accumulator steps as a
        # single-line `key=value key=value` string. A value that is itself a
        # BLOCK is rendered recursively as `{ ... }`, so nested accumulator
        # blocks collapse to one line too.
        parts = []
        for it in items:
            _, key, _, val = it
            if is_node(val, "BLOCK"):
                parts.append(f"{key} = {{ {self._inline_accumulator(val[1])} }}")
            else:
                parts.append(f"{key}={unwrap_tag(val)}")
        return " ".join(parts)

    @staticmethod
    def _rand_is_int_literal(tok):
        try:
            int(str(tok)); return True
        except (TypeError, ValueError):
            return False

    # scope->$macro(args)  ->  scope = { <expanded macro body> }. The macro_call
    # child already expanded to a list of statements; wrap it in the
    # scope-transition block.
    def scoped_macro_call(self, items):
        scope = self._scope_name(items[0])
        body = items[1]
        if not isinstance(body, list):
            body = [body]
        return assign_node(scope, block_node(body))

    # scope->func(arg)  ->  scope = { func = arg }
    def scoped_func_call(self, items):
        # items: [scope, func, arg or None]
        scope = self._scope_name(items[0])
        func  = str(items[1])
        arg   = items[2] if len(items) > 2 else None
        self._reject_expr(arg, f"{scope}->{func}(", ")")

        inner_val = "yes" if arg is None else arg
        return assign_node(scope, block_node([assign_node(func, inner_val)]))

    # One-line prefixed scope + trigger:
    #   var:NAME[i]->func(arg)  ->  var:NAME^i = { func = arg }
    #   var:NAME->func(arg)     ->  var:NAME   = { func = arg }
    # items[0] is the PREFIXED_REF. An optional index `value` may follow (from
    # `[i]`), then the func-name token, then the call arg (None if empty).
    # The func name is the sole raw UNQUOTED_VALUE token; the index and the arg
    # are transformed values around it, so classify by position.
    def prefixed_scoped_call(self, items):
        ref = str(items[0])
        rest = list(items[1:])

        func_pos = 0
        for i, it in enumerate(rest):
            if hasattr(it, "type") and it.type == "UNQUOTED_VALUE":
                func_pos = i
                break

        func = str(rest[func_pos])
        index = rest[func_pos - 1] if func_pos >= 1 else None
        arg   = rest[func_pos + 1] if func_pos + 1 < len(rest) else None

        if index is not None:
            self._reject_expr(index, f"{ref}[", "]")
            name = f"{ref}^{unwrap_tag(index)}"
        else:
            name = ref

        self._reject_expr(arg, f"{name}->{func}(", ")")

        inner_val = "yes" if arg is None else arg
        return assign_node(name, block_node([assign_node(func, inner_val)]))
