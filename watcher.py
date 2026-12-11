"""Background watcher: re-runs compiler.py whenever an HSL source changes.
Windows-only (it uses the console window API to raise itself on a failure).
"""
import ctypes
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from modules.cli import build_arg_parser
from modules.macro_libraries import STDLIB_DIR
from modules.source_tree import walk_sources

EXTS = {".hsl", ".hml", ".include"}
HERE = os.path.dirname(os.path.abspath(__file__))


def raise_console():
    """Pull the console window to the foreground. Windows blocks
    SetForegroundWindow from background processes, so briefly attach to the
    current foreground thread's input queue to lift the restriction."""
    u32 = ctypes.windll.user32
    k32 = ctypes.windll.kernel32
    hwnd = k32.GetConsoleWindow()
    if not hwnd:
        return
    if u32.IsIconic(hwnd):
        u32.ShowWindow(hwnd, 9)  # SW_RESTORE

    fg = u32.GetForegroundWindow()
    if fg == hwnd:
        return

    cur_tid = k32.GetCurrentThreadId()
    fg_tid = u32.GetWindowThreadProcessId(fg, None)

    attached = fg_tid and fg_tid != cur_tid and u32.AttachThreadInput(cur_tid, fg_tid, True)
    try:
        u32.BringWindowToTop(hwnd)
        if not u32.SetForegroundWindow(hwnd):
            u32.FlashWindow(hwnd, True)  # fallback: blink in the taskbar
    finally:
        if attached:
            u32.AttachThreadInput(cur_tid, fg_tid, False)


def alert(code):
    if code == 0:
        return
    print(f"\a\033[91m*** COMPILATION FAILED (exit {code}) ***\033[0m")
    raise_console()


def snapshot(watch_dir):
    """Modification times of every HSL source under watch_dir. Nested git
    checkouts are skipped, as the compiler skips them."""
    out = {}
    for root, _dirs, files in walk_sources(watch_dir):
        for f in files:
            if os.path.splitext(f)[1] in EXTS:
                p = Path(root) / f
                try:
                    out[p] = p.stat().st_mtime
                except OSError:
                    continue
    return out


def poll_once(prev, snapshot_all, build):
    """One watcher tick: build when the sources differ from `prev`.

    Returns the snapshot the next tick compares against. It is the one taken
    BEFORE the build, so a file saved while the build runs still differs on
    the next tick and triggers another build. Generated .txt files are not
    sources, so the build's own output never triggers one.
    """
    cur = snapshot_all()
    if cur != prev:
        build()
    return cur


def main():
    ap = build_arg_parser("Rebuild HSL sources on every save (Windows).")
    ap.add_argument("--interval", type=float, default=0.4,
                    help="polling period in seconds (default: 0.4)")
    args = ap.parse_args()

    # The macro standard library is an input of every build too.
    watch_dirs = [Path(args.target_dir), Path(STDLIB_DIR)]

    cmd = [sys.executable, os.path.join(HERE, "compiler.py"), args.target_dir]
    if args.vanilla_root:
        cmd.append(args.vanilla_root)
    if args.force:
        cmd.append("--force")

    def snapshot_all():
        out = {}
        for d in watch_dirs:
            out.update(snapshot(d))
        return out

    def build():
        print(f"\n{datetime.now():%H:%M:%S %d.%m.%Y}")
        alert(subprocess.run(cmd).returncode)

    print(f"Watching {watch_dirs[0].resolve()}")

    prev = snapshot_all()
    try:
        while True:
            time.sleep(args.interval)
            prev = poll_once(prev, snapshot_all, build)
    except KeyboardInterrupt:
        print("\nStopped")


if __name__ == "__main__":
    main()
