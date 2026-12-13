from lark import Transformer
from modules.ast_nodes import (
    assign_node, block_node, block_items, block_scope, is_block_assign, is_node,
    unwrap_tag, with_block_items,
)
from modules.transformers.arrays       import ArraysMixin
from modules.transformers.assignments  import AssignmentsMixin
from modules.transformers.blocks       import BlocksMixin
from modules.transformers.conditions   import ConditionsMixin
from modules.transformers.control_flow import ControlFlowMixin
from modules.transformers.functions    import FunctionsMixin
from modules.transformers.loops        import LoopsMixin
from modules.transformers.macros       import MacrosMixin
from modules.transformers.misc         import MiscMixin
from modules.transformers.values       import ValuesMixin

# Persistent engine command -> its counterpart for a temp variable or array.
# A name is temp unless it carries the '&' marker; _lifetime_cmd picks the
# command from this one table.
_TEMP_COMMANDS = {
    "set_variable":                "set_temp_variable",
    "add_to_variable":             "add_to_temp_variable",
    "subtract_from_variable":      "subtract_from_temp_variable",
    "multiply_variable":           "multiply_temp_variable",
    "divide_variable":             "divide_temp_variable",
    "set_variable_to_random":      "set_temp_variable_to_random",
    "add_to_array":                "add_to_temp_array",
    "remove_from_array":           "remove_from_temp_array",
    "resize_array":                "resize_temp_array",
    "clear_array":                 "clear_temp_array",
    "get_highest_scored_country":  "get_highest_scored_country_temp",
    "get_sorted_scored_countries": "get_sorted_scored_countries_temp",
}


class HslTransformer(
    ArraysMixin,
    AssignmentsMixin,
    BlocksMixin,
    ConditionsMixin,
    ControlFlowMixin,
    FunctionsMixin,
    LoopsMixin,
    MacrosMixin,
    MiscMixin,
    ValuesMixin,
    Transformer
):
    def __init__(self, external_macros=None):
        super().__init__()
        # Macro library: name -> {"params", "body", "is_value"}. The compiler
        # passes one shared dict so every file sees every .hml macro.
        self.macros = external_macros if external_macros is not None else {}
        # Counter for compiler-generated names (break flags, rand temps).
        # Unique within one transform pass.
        self._gensym = 0

    def start(self, items):
        # Macro definitions transform to None; drop them, then compile
        # arithmetic expression trees into accumulator value-blocks.
        return self._lift_seq([item for item in items if item is not None])

    @staticmethod
    def _scope_name(v):
        """Normalise a scope head to its bare name.

        A scope head is either a plain name token (PREV, THIS, a variable) or a
        country tag. The tag reaches scope position as a raw COUNTRY_TAG token
        ("$HAI") rather than the ("COUNTRY_TAG", name) tuple that the value-level
        rule produces, so strip a leading '$' here.
        """
        if is_node(v, "COUNTRY_TAG"):
            return v[1]
        s = str(v)
        return s[1:] if s.startswith("$") else s

    def _flatten(self, items):
        # Splice nested lists (macro expansions / folded conditions) into one level.
        out = []
        for it in items:
            if isinstance(it, list):
                out.extend(self._flatten(it))
            else:
                out.append(it)
        return out

    # ---- variable lifetime ('&' = persistent; default = temp) ---------------
    # A bare variable is TEMP by default. A leading '&' on the name (after any
    # scope prefix, e.g. `&foo`, `global.&foo`) marks it PERSISTENT. The '&' is
    # a compiler marker only and is stripped before the name is emitted.

    @staticmethod
    def _var_is_temp(name):
        seg = str(name).rsplit(".", 1)[-1]
        return not seg.startswith("&")

    @staticmethod
    def _strip_persist(name):
        # Remove the '&' marker from the last dotted segment for output.
        s = str(name)
        head, sep, tail = s.rpartition(".")
        if tail.startswith("&"):
            return f"{head}{sep}{tail[1:]}"
        return s

    @staticmethod
    def _check_var_name(name):
        # A variable is temp by default and '&' marks persistent; a leading '_'
        # is no longer a temp marker and is rejected so old '_'-prefixed code
        # fails loudly instead of silently becoming a differently-scoped
        # variable. Checks the last dotted segment (after any scope prefix),
        # and after any '&' marker.
        seg = str(name).rsplit(".", 1)[-1]
        if seg.startswith("&"):
            seg = seg[1:]
        if seg.startswith("_"):
            raise ValueError(
                f"Variable name '{name}' starts with '_'. Underscores are no "
                f"longer a temp marker: variables are temp by default, and '&' "
                f"marks a persistent variable (e.g. &{seg.lstrip('_')}). Rename "
                f"to drop the leading underscore."
            )
        return name

    def _lifetime_cmd(self, persistent_cmd, name):
        """The engine command for `name`: `persistent_cmd` when the name
        carries '&', otherwise its temp counterpart."""
        if self._var_is_temp(name):
            return _TEMP_COMMANDS[persistent_cmd]
        return persistent_cmd

    def _variable_effect(self, persistent_cmd, name, value, target=None):
        """`cmd = { target = value }`, the command picked by `name`'s lifetime.
        `target` defaults to the name without its '&' marker."""
        if target is None:
            target = self._strip_persist(name)
        return assign_node(self._lifetime_cmd(persistent_cmd, name),
                           block_node([assign_node(target, value)]))

    # ---- loops -----------------------------------------------------------------

    def _resolve_breaks(self, items):
        """Rewrite ("BREAK",) markers in a loop body into a flag-setting
        statement, recursing into nested blocks (a break may sit inside an if)
        and nested statement lists (a match). Returns (new_items,
        flag_name_or_None). The flag is allocated once per loop that contains
        at least one break; _loop declares it in the loop header.
        """
        flag = None

        def walk(seq):
            nonlocal flag
            out = []
            for it in seq:
                if is_node(it, "BREAK"):
                    if flag is None:
                        flag = f"hsl_break{self._gensym}"
                        self._gensym += 1
                    out.append(assign_node("set_temp_variable",
                                           block_node([assign_node(flag, 1)])))
                elif isinstance(it, list):
                    out.append(walk(it))
                elif is_block_assign(it):
                    out.append(with_block_items(it, walk(block_items(it[3]))))
                else:
                    out.append(it)
            return out

        return walk(list(items)), flag

    def _loop(self, key, header, block_ast):
        """`key = { header... [break = flag] body... }`: an engine loop effect.
        A `break` in the body becomes a flag that the header declares."""
        body, flag = self._resolve_breaks(block_items(block_ast))
        items = list(header)
        if flag is not None:
            items.append(assign_node("break", flag))
        return assign_node(key, block_node(items + body))

    # ---- arithmetic -> accumulator value-blocks -----------------------------
    # An arithmetic expression is parsed into a tree:
    #   ("MATH", op, left, right)   binary op, op in + - * / % **
    #   ("MATHFN", name, [args])    builtin: sqrt / abs / round / clamp
    # HoI4 has no inline math, but it *does* have accumulator "value = { ... }"
    # blocks (see script_math_functions docs): a block starts from `value = X`
    # and applies a sequence of ops (add/subtract/multiply/divide/mod/pow/
    # root/round/clamp) left to right. We compile a whole tree into ONE such
    # nested block, so `(1 + 2) * 3` becomes
    #   value = { value = { value = 1  add = 2 }  multiply = 3 }
    # No temp variables are generated. Operator precedence and associativity are
    # already baked into the tree by the grammar cascade, so compilation is a
    # straight structural walk.
    #
    # A statement sequence may contain nested lists (operator-macro expansions,
    # folded conditions); generate_hoi4_code flattens those at render time, so we
    # flatten here first - otherwise MATH nodes hiding inside a spliced list are
    # never visited.
    _MATH_CMD = {
        "+":  "add",
        "-":  "subtract",
        "*":  "multiply",
        "/":  "divide",
        "%":  "mod",
        "**": "pow",
    }

    def _is_expr(self, v):
        return is_node(v, "MATH") or is_node(v, "MATHFN")

    def _expr_to_str(self, v):
        # Best-effort source-like rendering of an expression tree, for error
        # messages. Not a full round-trip - just enough to point the user at the
        # offending expression.
        if is_node(v, "MATH"):
            return f"{self._expr_to_str(v[2])} {v[1]} {self._expr_to_str(v[3])}"
        if is_node(v, "MATHFN"):
            inner = ", ".join(self._expr_to_str(a) for a in v[2])
            return f"{v[1]}({inner})"
        if is_node(v, "COUNTRY_TAG"):
            return f"${v[1]}"
        return str(v)

    def _reject_expr(self, value, before, after):
        """Raise when `value` is an arithmetic expression. HoI4 rejects an
        inline value-block where a trigger, an effect argument or a comparison
        expects a scalar (confirmed in-game on v1.19.2). The message shows the
        use as `before` + value + `after`, then the fix through a temp."""
        if not self._is_expr(value):
            return
        expr = self._expr_to_str(value)
        raise ValueError(
            f"Arithmetic expression cannot be used directly in "
            f"'{before}{expr}{after}'. HoI4 rejects an inline value-block "
            f"here. Assign it to a (temp) variable first, e.g.:\n"
            f"    tmp = {expr}\n"
            f"    {before}tmp{after}"
        )

    def _acc_operand(self, v):
        # Value that goes on the right of an accumulator op (value=/add=/...).
        # A sub-expression becomes a nested accumulator BLOCK; a scalar is
        # emitted verbatim (tags unwrapped to bare identifiers).
        if self._is_expr(v):
            return block_node(self._compile_expr(v))
        return unwrap_tag(v)

    def _compile_expr(self, node):
        # Returns a list of accumulator ASSIGN steps for one expression node,
        # suitable as the body of a BLOCK. The list always begins with a
        # `value = ...` seed.
        if node[0] == "MATH":
            _, op, left, right = node
            cmd = self._MATH_CMD.get(op, "unknown_math_op")
            return [
                assign_node("value", self._acc_operand(left)),
                assign_node(cmd, self._acc_operand(right)),
            ]

        # MATHFN
        _, name, args = node
        seed = assign_node("value", self._acc_operand(args[0]))
        if name == "sqrt":
            # root of degree 2; second arg would be the degree if we ever add it.
            return [seed, assign_node("root", 2)]
        if name == "round":
            return [seed, assign_node("round", "yes")]
        if name == "abs":
            # |x| = x * sign, sign = (x > 0) * 2 - 1 (gives 0 for x = 0). Exact,
            # unlike sqrt(x ** 2): root is approximate and the square of a big
            # value can overflow the engine's fixed-point range.
            x = self._acc_operand(args[0])
            sign = block_node([assign_node("value", x),
                               assign_node("greater_than", 0),
                               assign_node("multiply", 2),
                               assign_node("subtract", 1)])
            return [seed, assign_node("multiply", sign)]
        if name == "clamp":
            lo = self._acc_operand(args[1])
            hi = self._acc_operand(args[2])
            return [seed, assign_node("clamp", block_node([assign_node("min", lo),
                                                           assign_node("max", hi)]))]
        return [seed, assign_node("unknown_math_func", name)]

    def _lift_seq(self, stmts):
        out = []
        for s in self._flatten(stmts):
            # A bare RANDCALL (rand*() used as a statement, not `var = rand*()`)
            # is built here into its effect(s). rand_assign handles the
            # assignment form before reaching this point.
            if is_node(s, "RANDCALL"):
                built = self._build_rand(s[1], s[2])
                if isinstance(built, list):
                    out.extend(self._lift_stmt(x) for x in built)
                else:
                    out.append(self._lift_stmt(built))
            else:
                out.append(self._lift_stmt(s))
        return out

    def _lift_value(self, v):
        # Rewrite a value slot: expression -> accumulator BLOCK; BLOCK -> recurse
        # into its children; scalar -> unchanged.
        if self._is_expr(v):
            return block_node(self._compile_expr(v))
        if is_node(v, "BLOCK"):
            inner = self._flatten(block_items(v))
            return block_node([self._lift_stmt(ist) for ist in inner], block_scope(v))
        return v

    def _lift_stmt(self, s):
        # Rewrite any arithmetic trees inside a statement's value slot in place.
        if not (is_node(s, "ASSIGN") and len(s) == 4):
            return s
        _, left, op, right = s
        return assign_node(left, self._lift_value(right), op)
