"""Compile every case and show whether HSL rejects it.

    venv/Scripts/python .scratch/llm-safe-hsl/catalogue/check.py [--show]

A case is a mistake somebody really made or a probe for one. The specification
is met when no case is ACCEPTED. A rejected case counts only when the error is
about its mistake, so read the reason with --show. Everything is compiled in a
temporary folder.
"""
import contextlib
import io
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.dont_write_bytecode = True
import compiler  # noqa: E402

VANILLA_TREE = "focus_tree = {\n\tid = test\n\tfocus = {\n\t\tid = AAA_first\n\t}\n}\n"


def folder_of(name):
    if name.endswith(".include"):
        return "common/national_focus"
    return "common/on_actions" if ".on_actions." in name else "common/scripted_effects"


def main():
    names = sorted(os.listdir(os.path.join(HERE, "cases")))
    with tempfile.TemporaryDirectory(prefix="hsl-cases-") as base:
        mod, game = os.path.join(base, "mod"), os.path.join(base, "game")
        for name in names:
            os.makedirs(os.path.join(mod, folder_of(name)), exist_ok=True)
            os.makedirs(os.path.join(game, folder_of(name)), exist_ok=True)
            shutil.copy(os.path.join(HERE, "cases", name), os.path.join(mod, folder_of(name)))
            if name.endswith(".include"):
                stem = os.path.splitext(name)[0]
                with open(os.path.join(game, folder_of(name), stem + ".txt"), "w") as f:
                    f.write(VANILLA_TREE)
        log = io.StringIO()
        with contextlib.redirect_stdout(log):
            compiler.compile_folder(mod, game, force=True)
        # One chunk of the log per file, headed by "Compiling: path..." or "Including: path...".
        chunks = re.split(r"^(?:Compiling|Including): (.+?)\.\.\.$", log.getvalue(), flags=re.M)
        errors = {os.path.basename(p): t.split("-" * 50)[0].strip()
                  for p, t in zip(chunks[1::2], chunks[2::2])}
        accepted = 0
        for name in names:
            out = os.path.join(mod, folder_of(name), os.path.splitext(name)[0] + ".txt")
            built = os.path.exists(out)
            accepted += built
            print(f"{'ACCEPTED' if built else 'rejected'}  {name}")
            if "--show" in sys.argv:
                text = errors.get(name, "")
                if built:
                    with open(out) as f:
                        text = "".join(f.readlines()[1:]).strip()
                print("\n".join("    " + s for s in text.splitlines()))
        print(f"{accepted} of {len(names)} cases are accepted")


main()
