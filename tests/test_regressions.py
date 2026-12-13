"""Regression tests for compiler bugs that used to produce wrong output
silently: each case either compiles to the expected script or must fail.

Run: python tests/test_regressions.py
"""
import contextlib
import io
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from compiler import compile_folder  # noqa: E402
from modules.pruning import GENERATED_MARKER, prune_orphan_txt  # noqa: E402
from modules.splicing import normalize_flat_aborts  # noqa: E402


def compile_hsl(source):
    """Compile one .hsl source. Returns the output text, or None on error."""
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "t.hsl").write_text(source, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            ok = compile_folder(tmp, force=True)
        return (Path(tmp) / "t.txt").read_text(encoding="utf-8") if ok else None


def squash(text):
    return " ".join(text.split())


def test_break_inside_while_sets_the_loop_flag():
    out = compile_hsl(
        "effect:\n"
        "  while x < 10:\n"
        "    x += 1\n"
        "    if x == 5:\n"
        "      break\n")
    assert out is not None
    flat = squash(out)
    assert "break = hsl_break0" in flat, out
    assert "set_temp_variable = { hsl_break0 = 1 }" in flat, out


def test_break_in_a_scope_loop_is_an_error():
    assert compile_hsl(
        "effect:\n"
        "  for c in every_country():\n"
        "    break\n") is None


def test_tuple_swap_is_an_error():
    assert compile_hsl("effect:\n  a, b = b, a\n") is None


def test_persistent_tuple_swap_is_an_error():
    assert compile_hsl("effect:\n  &a, &b = b, a\n") is None


def test_flat_abort_with_multiple_conditions_wraps_in_and():
    src = (
        "ROM_communist_ttbe = {\n"
        "\tabort = {\n"
        "\t\tis_subject = yes\n"
        "\t\tOVERLORD = {\n"
        "\t\t\tnot = { has_government = communism }\n"
        "\t\t}\n"
        "\t}\n"
        "}\n"
    )
    out = squash(normalize_flat_aborts(src))
    assert "abort = { OR = { AND = { is_subject = yes OVERLORD = { not = { has_government = communism } } } } }" in out, out


def test_flat_abort_with_single_condition_stays_direct_in_or():
    src = (
        "ROM_hist = {\n"
        "\tabort = {\n"
        "\t\tis_subject = yes\n"
        "\t}\n"
        "}\n"
    )
    out = squash(normalize_flat_aborts(src))
    assert "abort = { OR = { is_subject = yes } }" in out, out
    assert "AND" not in out, out


def test_independent_tuple_assign_still_works():
    out = compile_hsl("effect:\n  a, b = 1, 2\n")
    assert out is not None
    assert "set_temp_variable = { a = 1 }" in out
    assert "set_temp_variable = { b = 2 }" in out


def test_ampersand_inside_a_name_is_not_swallowed():
    out = compile_hsl("effect:\n  has_idea(x&y)\n")
    assert out is not None
    flat = squash(out)
    assert "AND = { has_idea = x has_idea = y }" in flat, out
    assert "xy" not in flat, out


def test_persistent_marker_is_still_stripped():
    out = compile_hsl("effect:\n  &a = 1\n  GER.&b = 2\n")
    assert out is not None
    assert "set_variable = { a = 1 }" in out, out
    assert "set_variable = { GER.b = 2 }" in out, out


def test_abs_uses_an_exact_sign_instead_of_a_root():
    out = compile_hsl("effect:\n  g = abs(y)\n")
    assert out is not None
    flat = squash(out)
    assert "root" not in flat and "pow" not in flat, out
    assert "greater_than = 0" in flat, out


def test_underscore_loop_variable_is_rejected():
    assert compile_hsl("effect:\n  for _i in range(3):\n    pass\n") is None


def test_prune_keeps_hand_written_txt():
    with tempfile.TemporaryDirectory() as tmp:
        hand = Path(tmp) / "override.txt"
        orphan = Path(tmp) / "orphan.txt"
        hand.write_text("ideas = {\n}\n", encoding="utf-8")
        orphan.write_text(GENERATED_MARKER + "\nx = 1\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            removed = prune_orphan_txt(tmp)
        assert removed == 1
        assert hand.exists(), "hand-written .txt was deleted"
        assert not orphan.exists(), "generated orphan was kept"


def test_not_equal_against_a_country_tag_is_negated():
    out = compile_hsl("effect:\n  if original_tag != $GER:\n    x = 1\n")
    assert out is not None
    flat = squash(out)
    assert "limit = { NOT = { original_tag = GER } }" in flat, out


def test_equal_against_a_country_tag_stays_a_plain_trigger():
    out = compile_hsl("effect:\n  if original_tag == $GER:\n    x = 1\n")
    assert out is not None
    assert "limit = { original_tag = GER }" in squash(out), out


def test_ordering_against_a_country_tag_is_an_error():
    assert compile_hsl("effect:\n  if original_tag > $GER:\n    x = 1\n") is None


def test_arithmetic_on_the_right_of_a_comparison_is_an_error():
    for op in (">=", "<=", "!=", "==", ">", "<"):
        src = f"effect:\n  if x {op} y + 1:\n    z = 1\n"
        assert compile_hsl(src) is None, op


def test_arithmetic_on_the_left_of_a_comparison_is_an_error():
    assert compile_hsl("effect:\n  if months - stamp < 12:\n    z = 1\n") is None


def test_break_inside_match_inside_while():
    out = compile_hsl(
        "effect:\n"
        "  while x < 10:\n"
        "    x += 1\n"
        "    match x:\n"
        "      case 5:\n"
        "        break\n")
    assert out is not None
    flat = squash(out)
    assert "break = hsl_break0" in flat, out
    assert "set_temp_variable = { hsl_break0 = 1 }" in flat, out


def test_else_after_if_defined_is_resolved_at_compile_time():
    src = (
        "macro wait(_days_=null):\n"
        "  if defined(_days_):\n"
        "    days(_days_)\n"
        "  else:\n"
        "    days(7)\n"
        "effect:\n"
        "  $wait()\n"
        "effect2:\n"
        "  $wait(3)\n")
    out = compile_hsl(src)
    assert out is not None
    flat = squash(out)
    assert "else" not in flat and "defined" not in flat, out
    assert "effect = { days = 7 }" in flat, out
    assert "effect2 = { days = 3 }" in flat, out


def test_runtime_elif_after_a_failed_defined_test_becomes_the_if():
    src = (
        "macro pick(_a_=null):\n"
        "  if defined(_a_):\n"
        "    days(_a_)\n"
        "  elif x > 1:\n"
        "    days(2)\n"
        "  else:\n"
        "    days(3)\n"
        "effect:\n"
        "  $pick()\n")
    out = compile_hsl(src)
    assert out is not None
    flat = squash(out)
    assert "effect = { if = { limit = { check_variable = { x > 1 } } days = 2 } "\
           "else = { days = 3 } }" in flat, out


def test_negative_range_step_counts_down():
    out = compile_hsl("effect:\n  for i in range(10, 0, -1):\n    log(\"[?i]\")\n")
    assert out is not None
    flat = squash(out)
    assert "start = 10 end = 0 compare = greater_than add = -1" in flat, out


def test_positive_range_step_keeps_the_default_compare():
    out = compile_hsl("effect:\n  for i in range(0, 10, 2):\n    log(\"[?i]\")\n")
    assert out is not None
    assert "compare" not in out, out


def test_variable_range_step_is_an_error():
    assert compile_hsl("effect:\n  for i in range(0, 10, s):\n    pass\n") is None


def test_operator_macro_rejects_an_arithmetic_argument():
    assert compile_hsl("effect:\n  $clamp_variable(&z, 0, a + 1)\n") is None


def test_value_macro_keeps_an_arithmetic_argument():
    out = compile_hsl(
        "macro double(_x_):\n"
        "  _x_ * 2\n"
        "effect:\n"
        "  y = $double(a + 1)\n")
    assert out is not None
    flat = squash(out)
    assert "MATH" not in flat, out
    assert "y = { value = { value = a add = 1 } multiply = 2 }" in flat, out


def test_clamp_temp_variable_targets_a_temp_variable():
    out = compile_hsl("effect:\n  $clamp_temp_variable(x, 0, 1)\n")
    assert out is not None
    assert "clamp_temp_variable = {" in out, out


if __name__ == "__main__":
    tests = [(name, fn) for name, fn in globals().items()
             if name.startswith("test_") and callable(fn)]
    for name, fn in tests:
        fn()
        print(f"ok: {name}")
