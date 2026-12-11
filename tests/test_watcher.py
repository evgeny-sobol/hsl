"""Tests for the watcher's argument handling and polling.

Run: python tests/test_watcher.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from modules.cli import build_arg_parser  # noqa: E402
from watcher import poll_once  # noqa: E402


def test_paths_lose_stray_quotes_like_in_the_compiler():
    # `"C:\mod\" "C:\game\"` on Windows reaches argv as `C:\mod"` style strings.
    ap = build_arg_parser("test")
    ap.add_argument("--interval", type=float, default=0.4)
    args = ap.parse_args(['C:\\mod\\"', '"C:\\game"', "--interval", "1"])
    assert args.target_dir == "C:\\mod\\", args.target_dir
    assert args.vanilla_root == "C:\\game", args.vanilla_root


def test_a_save_during_the_build_triggers_another_build():
    sources = {"a.hsl": 1}         # file -> mtime, as snapshot() reports them
    builds = []

    def build():
        builds.append(dict(sources))
        if len(builds) == 1:
            sources["a.hsl"] = 2   # the user saves again while it builds

    prev = {"a.hsl": 0}
    for _ in range(3):
        prev = poll_once(prev, lambda: dict(sources), build)
    assert builds == [{"a.hsl": 1}, {"a.hsl": 2}], builds


if __name__ == "__main__":
    tests = [(name, fn) for name, fn in globals().items()
             if name.startswith("test_") and callable(fn)]
    for name, fn in tests:
        fn()
        print(f"ok: {name}")
