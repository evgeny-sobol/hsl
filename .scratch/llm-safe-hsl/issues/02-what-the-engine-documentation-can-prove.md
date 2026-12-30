# 02 - What the engine documentation can prove

Label: wayfinder:research
Type: research
Status: resolved
Blocked by: none

## Question

How much of HSL code can be checked from the files the game ships? Cover names, supported scopes, targets and argument
types of triggers and effects; scope-changing blocks and iterators; modifiers; dynamic variables; and what must come
from the vanilla scripts instead because the documentation lacks it. Give coverage numbers measured against the
compiled files of `_sandbox`, and say how the documentation changes with a game patch.

Report: branch `research/engine-knowledge`.

## Answer

The documentation of the game proves names and the calling scope. Together with the CWTools rules it covers nearly
everything the scope model needs. No version string ties the documentation to a game version.

| Fact                                 | Documentation of the game                          | CWTools rules (see "Ready-made validators")     |
|--------------------------------------|----------------------------------------------------|-------------------------------------------------|
| Names of triggers and effects        | all: 601 and 554, regular format                   | 585 and 551 of them                             |
| Scope in which a name may be used    | yes, 15 entries are blank                          | yes, for about 98% of the names                 |
| Scope a block leads to               | only in prose, for 31 effect iterators             | yes, 111 of 119 iterators, plus `owner` etc.    |
| Triggers that accept `<` and `>`     | no field, 57 examples in prose                     | yes, 66 and `date`                              |
| Argument types                       | no                                                 | yes, not measured                               |
| Starting scope of files and hooks    | 5 decision fields and 3 hooks                      | yes, 406 places                                 |
| Modifiers, dynamic variables         | 760 and 376 names, without a scope                 | not measured                                    |

- Names of scripted effects and triggers come from the script files: 2,526 in vanilla, 1,982 in Rt56, 1,063 in the mod.
- The starting scope of a scripted effect or trigger is in no source: it depends on the caller. "Scope model" has to
  decide whether the author declares it.
- The rules were read and counted, not tested in the game. Six iterators and `every_faction_member` have no target
  scope there and `random_list` needs none, so a small list of corrections in HSL stays necessary.

Report: branch `research/engine-knowledge`, `.scratch/llm-safe-hsl/research/02-engine-knowledge.md`.
