"""PROTOTYPE: ask Sonnet 5.6 (low) for code after reading guide.md. Uses the Claude account of the user.

    venv/Scripts/python .scratch/llm-safe-hsl/trial/run.py <out folder> <runs per task> [part of a task name ...]

Every answer goes to <out>/<task>.<n>.json, an existing answer is not asked for again.
"""
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SYSTEM = ("You write code in HSL, a small language for mods of Hearts of Iron IV. You have no tools here and cannot build. Answer with "
          "the complete files, each as a code block with its path above it. No explanation, unless you need something "
          "from the user.\n\n")


def ask(job):
    out, path, n = job
    name = os.path.splitext(os.path.basename(path))[0]
    target = os.path.join(out, f"{name}.{n}.json")
    if os.path.exists(target):
        return f"kept {name}.{n}"
    with open(os.path.join(HERE, "guide.md")) as f:
        system = SYSTEM + f.read()
    with open(path) as f:
        prompt = f.read()
    with tempfile.TemporaryDirectory(prefix="hsl-trial-") as empty:
        sys_file = os.path.join(empty, "system.md")
        with open(sys_file, "w") as f:
            f.write(system)
        done = subprocess.run(
            ["claude", "-p", "--model", "claude-sonnet-5-6", "--effort", "low", "--safe-mode", "--tools", "",
             "--system-prompt-file", sys_file, "--no-session-persistence", "--output-format", "json"],
            input=prompt, capture_output=True, text=True, encoding="utf-8", cwd=empty, timeout=300, shell=os.name == "nt")
    if done.returncode:
        return f"FAILED {name}.{n}: {done.stderr[:300]} {done.stdout[:300]}"
    with open(target, "w", encoding="utf-8") as f:
        f.write(done.stdout)
    return f"done {name}.{n}"


def main():
    out, runs, parts = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    paths = [os.path.join(HERE, d, f) for d in ("tasks", "fixes") for f in sorted(os.listdir(os.path.join(HERE, d)))]
    paths = [p for p in paths if not parts or any(x in p for x in parts)]
    with ThreadPoolExecutor(6) as pool:
        for line in pool.map(ask, [(out, p, n) for p in paths for n in range(1, runs + 1)]):
            print(line, flush=True)


main()
