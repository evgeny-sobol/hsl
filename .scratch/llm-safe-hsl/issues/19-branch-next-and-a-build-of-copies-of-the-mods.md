# 19 - The branch `next` and a build of copies of the mods

Status: ready-for-agent
Type: task
Blocked by: none

## What to build

One command takes the current sources of the shared core and both mods, copies them outside the mods, runs the script
of the move on the copies, builds them with the compiler at hand, and compares the result with a reference output byte
for byte. The script does nothing yet; later tickets add to it. It has a general part, which lives in this repo, and a
part about our mods with a file of decisions, which lives in the shared core.

The reference output comes from the same sources and the compiler in the folder `hsl`, which stays on `develop`
(`v0.1/v0.1.5`). The reference is made again whenever the sources of the mods change.

The branch `next` and its worktree `~/Repos/HoI4/hsl-next` exist already. All work on the compiler happens there, with the
Python of `hsl/venv`. The specification and the tickets change there too, not in the folder `hsl`.

## Acceptance criteria

- [ ] One command builds the copies of both mods and ends with `same` or a list of the files that differ, with a
      matching exit code.
- [ ] With the compiler as it is, both copies give the same `.txt` as the reference, 371 and 568 files.
- [ ] The command never writes into a mod, into the core or into the game.
- [ ] The parts of the script run on their own: a folder of old sources in, a folder of new ones out.
- [ ] The command refuses to run when the folder `hsl` is not on `develop`.
- [ ] The user has allowed the commits.

## Sources

- Specification: [spec.md](../spec.md), "Moving the mods", "Testing Decisions".
- Decisions and facts: [Migration of the mods](12-migration-of-the-mods.md).
