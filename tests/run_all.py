"""Run every test in tests/test_*.py.

Run: python tests/run_all.py
Each test file also runs on its own: python tests/test_<name>.py
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))


def main():
    failed = 0
    for path in sorted(HERE.glob("test_*.py")):
        spec = importlib.util.spec_from_file_location(path.stem, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for name, fn in vars(module).items():
            if not (name.startswith("test_") and callable(fn)):
                continue
            try:
                fn()
            except Exception as e:  # report every failure, then fail the run
                failed += 1
                print(f"FAIL: {path.name}::{name}: {type(e).__name__}: {e}")
            else:
                print(f"ok: {path.name}::{name}")
    print("all tests passed" if not failed else f"{failed} test(s) failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
