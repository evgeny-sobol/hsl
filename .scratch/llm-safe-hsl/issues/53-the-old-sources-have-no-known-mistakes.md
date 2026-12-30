# 53 - The old sources have no known mistakes

Status: ready-for-agent
Type: task
Blocked by: 49

## What to build

Everything the new compiler found in the mods is fixed in the old source, by normal commits with a line in the
changelog, so that the switch changes no behaviour. The rule tickets fix most of it on the way; this one closes the
list and takes what waited for the user.

Already known:

- `mate != sandbox_side_mate_a` in the shared scripted effects compares with `THIS`; a leader of a faction may fill
  both slots of allies;
- 134 focuses of `_sandbox-r56` with two `ai_will_do`, if the console test shows that one of them does nothing;
- comments of `$add_honor` and `$add_tyranny`, of the scenarios, and the GDD pages "Rivals System" and "Scenarios",
  which blame the form of the math for errors that came from a wrong line above it.

Waits for: "The guide and the whole catalogue".

## Acceptance criteria

- [ ] Every finding of the tickets before is fixed, or the user has decided to leave it.
- [ ] The script needs no special treatment of a mistake any more, and the copies still build.
- [ ] Fixes of the shared core are committed there first and synced to both mods.
- [ ] Changelog lines name no playtests.

## Sources

- Specification: [spec.md](../spec.md), "Moving the mods", "Further Notes".
- Decisions and facts: [Migration of the mods](12-migration-of-the-mods.md).
