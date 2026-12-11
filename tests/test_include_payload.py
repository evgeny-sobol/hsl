"""Regression tests for HSL control flow in `.include` payloads.

A payload line `else:` after an `if ...:` line at the same column is the HSL
else of that chain; any other `else:` header navigates into a vanilla
`else = { ... }` block.

Run: python tests/test_include_payload.py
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


def squash(text):
    return " ".join(text.split())


def compile_include(vanilla, include):
    """Run the real pipeline (HSL compiler included) on one .include and return
    the generated .txt text."""
    with tempfile.TemporaryDirectory() as tmp:
        van = Path(tmp) / "vanilla" / "events"
        mod = Path(tmp) / "mod" / "events"
        van.mkdir(parents=True)
        mod.mkdir(parents=True)
        (van / "x.txt").write_text(vanilla, encoding="utf-8")
        (mod / "x.include").write_text(include, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            ok = compile_folder(str(Path(tmp) / "mod"),
                                str(Path(tmp) / "vanilla"), force=True)
        assert ok, "compile reported errors"
        return (mod / "x.txt").read_text(encoding="utf-8")


VANILLA = (
    "country_event = {\n"
    "\tid = x.1\n"
    "\toption = {\n"
    "\t\tname = x.1.a\n"
    "\t}\n"
    "}\n"
)


def test_else_after_an_if_payload_line_is_hsl():
    out = compile_include(VANILLA, (
        "country_event:\n"
        "  option:\n"
        "    if x > 0:\n"
        "      add_stability(0.1)\n"
        "    else:\n"
        "      add_stability(-0.1)\n"))
    flat = squash(out)
    assert "if = { limit = { check_variable = { x > 0 } } add_stability = 0.1 }" in flat, out
    assert "else = { add_stability = -0.1 }" in flat, out


def test_else_after_an_elif_payload_line_is_hsl():
    out = compile_include(VANILLA, (
        "country_event:\n"
        "  option:\n"
        "    if x > 0:\n"
        "      add_stability(0.1)\n"
        "    elif x < 0:\n"
        "      add_stability(-0.1)\n"
        "    else:\n"
        "      add_stability(0)\n"))
    flat = squash(out)
    assert "else_if = {" in flat and "else = { add_stability = 0 }" in flat, out


def test_else_header_without_a_payload_if_navigates_into_vanilla_else():
    vanilla = (
        "option = {\n"
        "\tif = {\n"
        "\t\tlimit = { a = yes }\n"
        "\t}\n"
        "\telse = {\n"
        "\t\tb = yes\n"
        "\t}\n"
        "}\n"
    )
    out = transpile_include_source(
        vanilla, "option:\n  else:\n    c = yes\n",
        lambda lines: "\n".join(line.strip() for line in lines))
    assert out == ("option = {\n\tif = {\n\t\tlimit = { a = yes }\n\t}\n"
                   "\telse = {\n\t\tb = yes\n\t\tc = yes\n\t}\n}\n"), out


if __name__ == "__main__":
    tests = [(name, fn) for name, fn in globals().items()
             if name.startswith("test_") and callable(fn)]
    for name, fn in tests:
        fn()
        print(f"ok: {name}")
