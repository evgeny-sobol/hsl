# 54 - The switch and version 0.2.0

Status: ready-for-agent
Type: task
Blocked by: 48, 50, 51, 52, 53

## What to build

In one session, right after a release of the mods, the shared core and both mods move to the new language. Nobody
changes their sources during it. The reference output is made from the last old sources, the script converts the real
sources, both mods build, and the comparison allows only the five differences.

The generators, the checks, the shared rule about compiling and the sources change together: the rule gets the short
command and the sentence about `--guide`. Then `next` is merged into `develop` as version 0.2.0, the worktree is
removed, and the general part of the script is published with it.

Afterwards each mod runs once without a player.

Waits for: "Without the game, and after a patch"; "The trial with the real compiler"; "The generators of the core
write the new language"; "The checks of the mods read the new language"; "The old sources have no known mistakes".

## Acceptance criteria

- [ ] The user has allowed the session, the commits, the merge and the tag.
- [ ] The comparison of both mods shows only the allowed differences, and the script was run on fresh sources.
- [ ] One observer run of each mod shows no line in `error.log` that the run before the switch did not have.
- [ ] A saved game from the last release loads and goes on.
- [ ] An old project gets the message about HSL 0.1; its script converts the general forms of a small old project in a
      test.
- [ ] The core is committed first, both mods point at that commit, and the drift check is clean.
- [ ] `ReadMe.md` has the section about moving from 0.1.

## Sources

- Specification: [spec.md](../spec.md), "Moving the mods", "Order of the work".
- Decisions and facts: [Migration of the mods](12-migration-of-the-mods.md).
