# 26 - Unknown ids are errors

Status: ready-for-agent
Type: task
Blocked by: 25

## What to build

An event, focus, decision, mission, idea, technology, character, ideology, modifier, tag, state or localisation key
that is used must exist in one of the layers. The kind of an argument comes from the table; an argument of an unknown
kind is not checked. A name with a macro parameter is checked after substitution, and a name that the game builds
while it runs is left alone.

A definition of ours with the name of one in another file of a lower layer is an error with the path of that
definition, except where the game merges.

Waits for: "Folders and blocks decide what they hold".

## Acceptance criteria

- [ ] Case n2 fails with `unknown-name`.
- [ ] An id of the base mod is known in a project that has it and unknown in one that does not.
- [ ] Tags are known with their aliases and the tags of dynamic countries; `has_government(SWE)` is legal.
- [ ] Localisation keys are checked by the English files, also in a name built by a macro.
- [ ] A second definition of a name of the game gives `duplicate-name` with its place; `on_actions` may repeat.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Project index".
- Decisions and facts: [Project index](07-project-index.md).
