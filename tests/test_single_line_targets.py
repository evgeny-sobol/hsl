"""Regression tests for `.include` injection into single-line vanilla blocks.

An include may navigate into a block that is written on one line, such as
Rt56's `ai_will_do = { base = 1 }`. The compiler expands that block to the
multi-line form before injecting, and the text around it must stay as it was.

Run: python tests/test_single_line_targets.py
"""
import contextlib
import io
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from compiler import compile_folder  # noqa: E402
from modules.includes import transpile_include_source  # noqa: E402


def leaves(lines):
    """Stand-in for the HSL compiler: payload lines pass through unchanged."""
    return "\n".join(line.strip() for line in lines)


def inject(vanilla, include):
    return transpile_include_source(vanilla, include, leaves)


def squash(text):
    return " ".join(text.split())


def block_body(text, name):
    """Text between the braces of the first `name = { ... }` (plain brace count)."""
    head = name + " = {"
    i = text.index(head) + len(head)
    start = i
    depth = 1
    while depth:
        depth += {'{': 1, '}': -1}.get(text[i], 0)
        i += 1
    return text[start:i - 1]


def compile_include(vanilla, include):
    """Run the real pipeline (HSL compiler included) on one .include and return
    the generated .txt text."""
    with tempfile.TemporaryDirectory() as tmp:
        van = Path(tmp) / "vanilla" / "common" / "characters"
        mod = Path(tmp) / "mod" / "common" / "characters"
        van.mkdir(parents=True)
        mod.mkdir(parents=True)
        (van / "POR.txt").write_text(vanilla, encoding="utf-8")
        (mod / "POR.include").write_text(include, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            ok = compile_folder(str(Path(tmp) / "mod"),
                                str(Path(tmp) / "vanilla"), force=True)
        assert ok, "compile reported errors"
        return (mod / "POR.txt").read_text(encoding="utf-8")


RT56_POR = (
    "characters = {\n"
    "\tPOR_x = {\n"
    "\t\tadvisor = {\n"
    "\t\t\tai_will_do = { base = 1 }\n"
    "\t\t}\n"
    "\t}\n"
    "}\n"
)

RT56_INCLUDE = (
    "characters:\n"
    "  POR_x:\n"
    "    advisor:\n"
    "      ai_will_do:\n"
    "        +modifier:\n"
    "          factor = 2\n"
)


def test_rt56_one_line_ai_will_do_gets_the_injected_modifier():
    out = compile_include(RT56_POR, RT56_INCLUDE)
    assert out.count("ai_will_do = {") == 1, out
    body = squash(block_body(out, "ai_will_do"))
    assert "base = 1" in body, body
    assert "modifier = {" in body and "factor = 2" in body, body


def test_single_line_target_is_expanded_before_injection():
    out = inject("ch = {\n\tai_will_do = { base = 1 }\n}\n",
                 "ch:\n  ai_will_do:\n    weight = 2\n")
    assert out == ("ch = {\n\tai_will_do = {\n\t\tbase = 1\n"
                   "\t\tweight = 2\n\t}\n}\n"), out


def test_rt56_multi_line_ai_will_do_with_brace_after_text_is_injectable():
    # Shape of Rt56 national_focus/malaysia.txt: the body opens on its own line
    # but the closing brace follows `factor = 2`.
    vanilla = (
        "focus_tree = {\n"
        "\tfocus = {\n"
        "\t\tid = MAL_japanese_puppet\n"
        "\t\tai_will_do = {\n"
        "\t\t\tfactor = 2 }\n"
        "\t\tx = 19\n"
        "\t}\n"
        "}\n"
    )
    out = inject(vanilla,
                 "focus_tree:\n  focus[id = MAL_japanese_puppet]:\n"
                 "    ai_will_do:\n      weight = 2\n")
    assert out == ("focus_tree = {\n\tfocus = {\n\t\tid = MAL_japanese_puppet\n"
                   "\t\tai_will_do = {\n\t\t\tfactor = 2\n\t\t\tweight = 2\n\t\t}\n"
                   "\t\tx = 19\n\t}\n}\n"), out


def test_text_before_the_block_on_its_line_is_kept():
    out = inject("ch = {\n\tcost = 75 ai_will_do = { base = 1 }\n}\n",
                 "ch:\n  ai_will_do:\n    weight = 2\n")
    assert out == ("ch = {\n\tcost = 75 ai_will_do = {\n\t\tbase = 1\n"
                   "\t\tweight = 2\n\t}\n}\n"), out


def test_multi_line_block_with_brace_after_text_is_injectable():
    out = inject("ch = {\n\tai_will_do = {\n\t\tbase = 1 }\n}\n",
                 "ch:\n  ai_will_do:\n    weight = 2\n")
    assert out == ("ch = {\n\tai_will_do = {\n\t\tbase = 1\n"
                   "\t\tweight = 2\n\t}\n}\n"), out


def test_single_line_block_nested_in_a_same_line_navigated_parent():
    out = inject("ch = {\n\tadvisor = { ai_will_do = { base = 1 } }\n}\n",
                 "ch:\n  advisor:\n    ai_will_do:\n      weight = 2\n")
    assert out == ("ch = {\n\tadvisor = {\n\t\tai_will_do = {\n\t\t\tbase = 1\n"
                   "\t\t\tweight = 2\n\t\t}\n\t}\n}\n"), out


def test_single_line_block_after_another_block_on_its_line():
    # `foo = { ... }` is closed before the target, so the target is not nested
    # in it, yet a '{' sits in front of the target on the same line.
    out = inject("ch = {\n\tfoo = { a = 1 } advisor = { ai_will_do = { base = 1 } }\n}\n",
                 "ch:\n  advisor:\n    ai_will_do:\n      weight = 2\n")
    assert out == ("ch = {\n\tfoo = { a = 1 } advisor = { ai_will_do = {\n"
                   "\t\tbase = 1\n\t\tweight = 2\n\t} }\n}\n"), out


def test_nested_single_line_block_injected_into_the_inner_block():
    out = inject("ch = {\n\tai_will_do = { modifier = { factor = 2 } }\n}\n",
                 "ch:\n  ai_will_do:\n    modifier:\n      add = 1\n")
    assert out == ("ch = {\n\tai_will_do = {\n\t\tmodifier = {\n\t\t\tfactor = 2\n"
                   "\t\t\tadd = 1\n\t\t}\n\t}\n}\n"), out


def test_nested_single_line_block_is_kept_when_injecting_the_outer_block():
    out = inject("ch = {\n\tai_will_do = { modifier = { factor = 2 } }\n}\n",
                 "ch:\n  ai_will_do:\n    weight = 2\n")
    assert out == ("ch = {\n\tai_will_do = {\n\t\tmodifier = {\n\t\t\tfactor = 2\n"
                   "\t\t}\n\t\tweight = 2\n\t}\n}\n"), out


def test_quoted_braces_several_statements_and_trailing_comment():
    out = inject('ch = {\n\tai_will_do = { name = "a { b } c" base = 1 } # keep\n}\n',
                 "ch:\n  ai_will_do:\n    weight = 2\n")
    assert out == ('ch = {\n\tai_will_do = {\n\t\tname = "a { b } c"\n\t\tbase = 1\n'
                   "\t\tweight = 2\n\t} # keep\n}\n"), out


def test_text_after_the_closing_brace_stays_on_that_line():
    out = inject("ch = {\n\tai_will_do = { base = 1 } cost = 5\n}\n",
                 "ch:\n  ai_will_do:\n    weight = 2\n")
    assert out == ("ch = {\n\tai_will_do = {\n\t\tbase = 1\n\t\tweight = 2\n"
                   "\t} cost = 5\n}\n"), out


def test_removal_of_a_single_line_sibling_leaves_the_others():
    out = inject("ideas = {\n\tGXC_a = { x = 1 }\n\tGXC_b = { y = 2 }\n}\n",
                 "ideas:\n  -GXC_a:\n")
    assert out == "ideas = {\n\tGXC_b = { y = 2 }\n}\n", out


def test_removal_of_a_block_that_shares_its_line_keeps_that_text():
    out = inject("ch = {\n\tcost = 75 ai_will_do = { base = 1 }\n}\n",
                 "ch:\n  -ai_will_do:\n")
    assert out == "ch = {\n\tcost = 75\n}\n", out


def test_removal_inside_a_single_line_parent():
    out = inject("ch = { cost = 1 ai_will_do = { base = 1 } }\n",
                 "ch:\n  -ai_will_do:\n")
    assert out == "ch = {\n\tcost = 1\n}\n", out


def test_removal_with_text_after_the_block_keeps_that_text():
    out = inject("ch = {\n\tai_will_do = { base = 1 } cost = 5\n}\n",
                 "ch:\n  -ai_will_do:\n")
    assert "ai_will_do" not in out and "base" not in out, out
    assert "cost = 5" in out, out


def test_injections_into_two_single_line_blocks_in_one_file():
    out = inject("ch = {\n\tPOR_x = { ai_will_do = { base = 1 } }\n"
                 "\tPOR_y = { ai_will_do = { base = 2 } }\n}\n",
                 "ch:\n  POR_x:\n    ai_will_do:\n      weight = 2\n"
                 "  POR_y:\n    ai_will_do:\n      weight = 3\n")
    assert out == ("ch = {\n\tPOR_x = {\n\t\tai_will_do = {\n\t\t\tbase = 1\n"
                   "\t\t\tweight = 2\n\t\t}\n\t}\n"
                   "\tPOR_y = {\n\t\tai_will_do = {\n\t\t\tbase = 2\n"
                   "\t\t\tweight = 3\n\t\t}\n\t}\n}\n"), out


def test_two_navigate_nodes_into_the_same_single_line_block():
    out = inject("ch = {\n\tai_will_do = { base = 1 }\n}\n",
                 "ch:\n  ai_will_do:\n    weight = 2\n"
                 "ch:\n  ai_will_do:\n    weight = 3\n")
    assert out.count("ai_will_do = {") == 1, out
    body = squash(block_body(out, "ai_will_do"))
    assert "base = 1" in body and "weight = 2" in body and "weight = 3" in body, body


if __name__ == "__main__":
    tests = [(name, fn) for name, fn in globals().items()
             if name.startswith("test_") and callable(fn)]
    for name, fn in tests:
        fn()
        print(f"ok: {name}")
