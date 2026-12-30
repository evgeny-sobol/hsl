# 48 - Without the game, and after a patch

Status: ready-for-agent
Type: task
Blocked by: 28

## What to build

`--without-game` runs the checks that need only the project, builds no `.include`, and ends with `partial:` and a list
of what was not checked. Without the option a missing game stays an error.

A command for the maintainer compares the table and the corrections with the installed game. It lists triggers and
effects that are new or gone, and corrections that the game contradicts or no longer needs.

Waits for: "Payloads are checked where they land".

## Acceptance criteria

- [ ] A partial build never ends with `ok:` and says what it skipped.
- [ ] Checks that arrive with later tickets either work without the game or are listed as skipped; a test compares
      both lists with the codes.
- [ ] With a changed made-up game the command lists a new trigger, a removed one and a correction that is no longer
      needed.
- [ ] Run on the installed game 1.20.2.1, its list has been read and the missing entries were added with proofs.

## Sources

- Specification: [spec.md](../spec.md), "Project index", "Corrections".
- Decisions and facts: [Project index](07-project-index.md), [Engine quirks](16-engine-quirks.md).
