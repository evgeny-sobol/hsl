import re

from modules.ast_nodes import (
    block_items, is_block_assign, is_node, unwrap_tag, with_block_items,
)


def _unquote(value):
    """`'">"'` -> `">"`: a quoted macro argument used as a bare token."""
    if isinstance(value, str) and len(value) >= 2 and value[0] == '"' and value[-1] == '"':
        return value[1:-1]
    return value


class MacrosMixin:
    # Macro Definition
    def macro_def(self, items):
        macro_name = str(items[0])

        # Check if parameters were provided
        if len(items) == 3:
            params = items[1]
            block_ast = items[2]
        else:
            params = []
            block_ast = items[1]

        # `params` is a list of (name, default) tuples; default is None when the
        # parameter is required. Enforce Python-style ordering: once a parameter
        # has a default, every parameter after it must have one too - otherwise
        # filling missing trailing args from defaults would be ambiguous.
        seen_default = False
        for name, default in params:
            if default is None:
                if seen_default:
                    raise ValueError(
                        f"Error: Macro '{macro_name}': required parameter '{name}' "
                        f"cannot follow a parameter with a default value."
                    )
            else:
                seen_default = True

        # Store both parameters and the body block.
        # A body that is exactly one bare value expression (("EXPR", v)) marks a
        # *value macro*: calling it in a value position substitutes that
        # expression. Anything else is an ordinary *operator macro* whose body is
        # a list of statements spliced in at the call site.
        body_items = block_items(block_ast)
        if len(body_items) == 1 and is_node(body_items[0], "EXPR"):
            self.macros[macro_name] = {
                "params": params,
                "body": body_items[0][1],   # the value expression itself
                "is_value": True,
            }
        else:
            self.macros[macro_name] = {
                "params": params,
                "body": body_items,
                "is_value": False,
            }
        return None

    # Macro Call: `$name(args)`
    def macro_call(self, items):
        # Extract the name and strip the leading '$' prefix character
        macro_name = str(items[0])[1:]

        # Check if arguments were provided
        if len(items) == 2:
            args = items[1]
        else:
            args = []

        macro_data = self.macros.get(macro_name)
        if not macro_data:
            raise ValueError(f"Error: Macro '{macro_name}' is not found in the library!")

        params = macro_data["params"]      # list of (name, default) tuples
        body = macro_data["body"]

        param_names = [p[0] for p in params]
        defaults    = [p[1] for p in params]
        required    = sum(1 for d in defaults if d is None)  # defaults are trailing

        # Validation: allow anywhere from `required` up to len(params) arguments.
        if not (required <= len(args) <= len(params)):
            if required == len(params):
                expected = f"{len(params)}"
            else:
                expected = f"{required} to {len(params)}"
            raise ValueError(
                f"Error: Macro '{macro_name}' expects {expected} arguments, "
                f"but got {len(args)}!"
            )

        # Fill the missing trailing arguments from their defaults.
        effective_args = list(args) + defaults[len(args):]

        # An operator macro may place an argument anywhere: in a trigger or
        # effect argument, a comparison, a name. HoI4 rejects an inline
        # value-block in most of those, so only a value macro, whose body is
        # one expression, takes an arithmetic argument.
        if not macro_data["is_value"]:
            for name, arg in zip(param_names, effective_args):
                if self._is_expr(arg):
                    raise ValueError(
                        f"Macro '{macro_name}': argument '{name}' is an "
                        f"arithmetic expression ('{self._expr_to_str(arg)}'). "
                        f"Assign it to a (temp) variable first and pass the "
                        f"variable.")

        # Map parameter names to arguments: {'_country_': 'SWE', ...}
        param_map = dict(zip(param_names, effective_args))

        # Parameters the CALLER actually supplied (defaults don't count): this
        # is what `if defined(_p_):` tests at compile time.
        provided = set(param_names[:len(args)])

        # Resolve compile-time `if defined(...)` chains first, then substitute.
        body = self._resolve_defined(body, provided)
        return self._replace_args_in_ast(body, param_map)

    # Compile-time `if defined(_p_):` - resolved at expansion time against the
    # parameters the caller supplied, so nothing of it survives into the
    # output. It may head a chain: `elif defined(...)` and `else` follow it like
    # a runtime chain. The first branch whose test holds is spliced inline
    # (without the `if`); the rest of the chain is dropped. When no test holds,
    # the `else` body is spliced, and a runtime `elif` takes over the chain as
    # a plain `if`.
    def _resolve_defined(self, node, provided):
        if isinstance(node, list):
            return self._resolve_defined_seq(node, provided)
        if is_block_assign(node):
            return with_block_items(
                node, self._resolve_defined_seq(block_items(node[3]), provided))
        return node

    def _resolve_defined_seq(self, items, provided):
        out = []
        # None: no compile-time chain is open. "taken": a branch was spliced,
        # so the rest of the chain is dropped. "open": every test so far failed.
        state = None
        for item in items:
            key = item[1] if is_block_assign(item) else None

            if key == "else_if" and state == "open":
                # Re-test it as the head of the remaining chain.
                item = ("ASSIGN", "if", item[2], item[3])
                key = "if"

            if key in ("else_if", "else") and state == "taken":
                if key == "else":
                    state = None
                continue

            if key == "else" and state == "open":
                out.extend(self._resolve_defined_seq(block_items(item[3]), provided))
                state = None
                continue

            if key == "if":
                names = self._defined_names(block_items(item[3]))
                if names is not None:
                    if all(n in provided for n in names):
                        body = [it for it in block_items(item[3])
                                if not is_block_assign(it, "limit")]
                        out.extend(self._resolve_defined_seq(body, provided))
                        state = "taken"
                    else:
                        state = "open"
                    continue

            # Comments between the branches of a chain do not end it.
            if not is_node(item, "COMMENT"):
                state = None
            out.append(self._resolve_defined(item, provided))
        return out

    @staticmethod
    def _defined_names(items):
        """Return the parameter names tested by a `defined(...)` limit block,
        or None when this `if` isn't a compile-time defined() test."""
        for it in items:
            if is_block_assign(it, "limit"):
                names = []
                for cond in block_items(it[3]):
                    if (is_node(cond, "ASSIGN") and len(cond) == 4
                            and cond[1] == "defined"):
                        names.append(str(cond[3]))
                    else:
                        return None          # mixed with real conditions
                return names or None
        return None

    # One parameter: name with an optional default value.
    # Returns (name, default) where default is None when absent.
    def macro_param(self, items):
        name = str(items[0])
        # items is [NAME] or [NAME, EQUAL_OP, <default>]: the EQUAL_OP token is
        # kept here, so the default is the LAST element, not items[1].
        default = items[-1] if len(items) > 1 else None
        return (name, default)

    # The parameter list: a list of (name, default) tuples.
    def macro_params(self, items):
        return list(items)

    # The argument list.
    def macro_args(self, items):
        return items

    # Substitute arguments into a macro body.
    def _replace_args_in_ast(self, node, param_map):
        if isinstance(node, str):
            return self._substitute_leaf(node, param_map)

        if isinstance(node, list):
            return [self._replace_args_in_ast(child, param_map) for child in node]

        if not (isinstance(node, tuple) and node):
            return node

        tag = node[0]
        # For an ASSIGN, the op slot (index 2) may receive an operator passed
        # as a quoted string (e.g. ">"); strip the surrounding quotes so it
        # lands in the operator position literally. Normal ops ("=", ">") are
        # never quoted, so this is a no-op for them.
        if tag == "ASSIGN" and len(node) == 4:
            left = self._replace_args_in_ast(node[1], param_map)
            op = _unquote(self._replace_args_in_ast(node[2], param_map))
            right = self._replace_args_in_ast(node[3], param_map)
            return ("ASSIGN", left, op, right)
        # A raw statement trigger (`raw field op val`) is emitted verbatim,
        # and HoI4 wants bare tokens (date < 1939.1.1, not "date" < "1939.1.1").
        # Args must be quoted at the call site so tokens like 1939.1.1 survive
        # parsing; strip the surrounding quotes off every slot here.
        if tag == "RAW_ASSIGN" and len(node) == 4:
            parts = [_unquote(self._replace_args_in_ast(node[i], param_map))
                     for i in (1, 2, 3)]
            return ("RAW_ASSIGN", parts[0], parts[1], parts[2])
        # Any other node: substitute in every slot but the tag.
        return (tag,) + tuple(self._replace_args_in_ast(child, param_map)
                              for child in node[1:])

    def _substitute_leaf(self, text, param_map):
        """Substitute arguments into one string leaf of a macro body.

        A leaf that is exactly a parameter name becomes the argument itself, so
        an arithmetic argument of a value macro stays an expression tree.
        Inside a longer string a parameter is replaced as a whole word, or as
        `{param}` inside an identifier (LocKey_x_{_c_}_tt -> LocKey_x_ROOT_tt);
        an expression cannot be spliced into text, so that is an error."""
        if text in param_map:
            return unwrap_tag(param_map[text])
        for param, arg in param_map.items():
            braced = "{" + str(param) + "}"
            word = re.compile(r'\b' + re.escape(str(param)) + r'\b')
            if braced not in text and not word.search(text):
                continue
            if self._is_expr(arg):
                raise ValueError(
                    f"Macro argument '{self._expr_to_str(arg)}' for '{param}' "
                    f"is an arithmetic expression and cannot be spliced into "
                    f"'{text}'. Assign it to a (temp) variable first.")
            value = str(unwrap_tag(arg))
            text = word.sub(value, text.replace(braced, value))
        return text
