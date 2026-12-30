# 21 - `hsl.toml`, all or nothing, and the verdict

Status: ready-for-agent
Type: task
Blocked by: 19

## What to build

`compiler.py <mod>` builds a mod whose `hsl.toml` names the game and the base mods. The whole project is compiled
before anything is written: with an error no `.txt` changes and none is removed, without one only the files whose
content changed are written. The last line is the verdict.

A project without `hsl.toml` is refused as a whole. The message says that it was written for HSL 0.1 and names the
script of the move and the last old version, `v0.1/v0.1.5`. This is the first change of the compiler on `next`,
because then the new compiler cannot spoil a mod when somebody runs it there by mistake.

An `.include` takes its source from the topmost layer below the project that has the file, `replace_path` hides a
folder, so `romania_ttbe` of `_sandbox-r56` builds without a hand-made copy.

This ticket also makes the first seam of the tests: a helper that puts a small project and a small made-up game with a
base mod into a temporary folder, runs the command, and gives back the exit code, the text and the files.

Waits for: "The branch `next` and a build of copies of the mods".

## Acceptance criteria

- [ ] A wrong file in a project with good ones leaves every `.txt` as it was and ends with exit code 1.
- [ ] A second build without a change writes nothing and says so in the verdict.
- [ ] A missing or wrong `hsl.toml` and a missing game end with `error[config]` and `error[no-game]`, exit code 2.
- [ ] `--verbose` lists the files; a clean build prints only the verdict, removed files and notes.
- [ ] `--force` is refused as an unknown option.
- [ ] Arguments can override the paths of `hsl.toml`.
- [ ] The watcher and the profiler use the same entry point and the same arguments.
- [ ] The copies of both mods get their `hsl.toml` from the script and give the same output as the reference;
      `romania_ttbe` gives the same output as its hand-made copy today.

## Sources

- Specification: [spec.md](../spec.md), "Project index", "Errors and output", "Moving the mods".
- Decisions and facts: [Project index](07-project-index.md), [Error messages](10-error-messages.md),
  [Migration of the mods](12-migration-of-the-mods.md).
