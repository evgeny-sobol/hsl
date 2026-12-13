"""HSL code generation: AST -> Hearts of Iron IV (Clausewitz) script text.

Pure rendering layer, the counterpart to the transformer (which does text->AST).
The node shapes are documented in modules/ast_nodes.py.
"""
import re

from modules.ast_nodes import block_items, block_scope, is_node
from modules.preprocess import EMPTY_LINE_MARKER


def resolve_scopes(text, scope_stack):
    if not isinstance(text, str):
        return text

    # Strip the persistent-variable marker '&' (compiler-only) from every
    # emitted name. It may sit at the start (`&foo`) or after a scope prefix
    # (`global.&foo`), never inside a word. Runs regardless of scope_stack so
    # reads are cleaned too.
    if "&" in text:
        text = re.sub(r'(?<![A-Za-z0-9_])&(?=[A-Za-z_])', '', text)

    if not scope_stack:
        return text

    # Traverse the stack backwards
    # Index 0 = last added item (THIS)
    # Index 1 = second to last item (PREV), and so on
    for index, var_name in enumerate(reversed(scope_stack)):
        pointer = "THIS" if index == 0 else ".".join(["PREV"] * index)

        # Match whole words only (\b) to avoid breaking partial matches
        text = re.sub(rf'\b{re.escape(var_name)}\b', pointer, text)

    return text


def generate_hoi4_code(ast, indent_level=0, scope_stack=None):
    """
    Recursively converts the AST back into Hearts of Iron IV source code.
    """
    if scope_stack is None:
        scope_stack = []

    spacing = "\t" * indent_level

    if isinstance(ast, list):
        return "".join(generate_hoi4_code(item, indent_level, scope_stack)
                       for item in ast)

    if isinstance(ast, tuple):
        node_type = ast[0]

        if node_type == "BREAK":
            raise ValueError(
                "'break' is only supported inside 'while', 'for x in range(...)' "
                "and 'for value, index in arr[]' loops; engine scope loops "
                "such as every_country() cannot be broken out of.")

        if node_type == "COMMENT":
            comment_text = ast[1]
            if comment_text == EMPTY_LINE_MARKER:
                return "\n"
            return f"{spacing}{comment_text}\n"

        if node_type == "RAW_INLINE":
            # Verbatim single-line block: `name = { body }`. body is emitted as
            # given (already normalized), only scope vars resolved to THIS/PREV.
            _, name, body = ast
            name = resolve_scopes(name, scope_stack)
            body = resolve_scopes(body, scope_stack)
            return f"{spacing}{name} = {{ {body} }}\n"

        if node_type == "RAW_BARE":
            # A single verbatim token on its own line (e.g. a focus id in an
            # ai_national_focuses list). No "= yes", just the token.
            val = resolve_scopes(ast[1], scope_stack)
            return f"{spacing}{val}\n"

        if node_type == "RAW_ASSIGN":
            # Verbatim trigger line `left op right`, no sugar (e.g. date < 1939.1.1).
            _, left, op, right = ast
            left = resolve_scopes(left, scope_stack)
            right = resolve_scopes(right, scope_stack)
            return f"{spacing}{left} {op} {right}\n"

        if node_type == "ASSIGN":
            _, left, op, right = ast

            left = resolve_scopes(left, scope_stack)

            if is_node(right, "BLOCK"):
                items = block_items(right)
                scope_var = block_scope(right)

                if scope_var:
                    scope_stack.append(scope_var)

                # A block with one plain `key op value` line renders on one line.
                if len(items) == 1 and is_node(items[0], "ASSIGN"):
                    _, inner_left, inner_op, inner_right = items[0]

                    if not isinstance(inner_right, (tuple, list)):
                        inner_left = resolve_scopes(inner_left, scope_stack)
                        if isinstance(inner_right, str) and not inner_right.startswith('"'):
                            inner_right = resolve_scopes(inner_right, scope_stack)

                        if scope_var:
                            scope_stack.pop()

                        return f"{spacing}{left} {op} {{ {inner_left} {inner_op} {inner_right} }}\n"

                block_content = generate_hoi4_code(items, indent_level + 1, scope_stack)

                if scope_var:
                    scope_stack.pop()

                return f"{spacing}{left} {op} {{\n{block_content}{spacing}}}\n"

            if isinstance(right, str) and not right.startswith('"'):
                right = resolve_scopes(right, scope_stack)
            return f"{spacing}{left} {op} {right}\n"

    if isinstance(ast, (str, int, float)):
        return f"{spacing}{ast}\n"

    return ""
