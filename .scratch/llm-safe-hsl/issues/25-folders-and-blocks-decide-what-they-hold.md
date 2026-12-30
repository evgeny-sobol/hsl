# 25 - Folders and blocks decide what they hold

Status: ready-for-agent
Type: task
Blocked by: 24

## What to build

An effect defined in `common/on_actions`, an effect among triggers, a trigger among effects and an unknown field are
errors that say what belongs there.

This brings the table made from the CWTools rules, kept in this repo as data with its MIT notice: what the top level
of a folder holds, what a block holds, how often a field may appear, which blocks change scope and to what, the scope
a trigger or an effect works on, the kinds of arguments, and which hooks set `ROOT` and `FROM`. A field is also known
when scripts of a lower layer use it in the same kind of block. The corrections win over both. Later tickets read the
rest of the table.

Waits for: "Unknown triggers and effects are errors".

## Acceptance criteria

- [ ] Case f1 fails with `wrong-folder`, case f5 with `wrong-block`.
- [ ] `availabe:` in a focus lists `available`.
- [ ] A folder that no lower layer has is an error; a folder that the table does not cover is not checked inside.
- [ ] `if`, `log` and the other names that are both a trigger and an effect are legal in both.
- [ ] A field that only the scripts of the made-up game use is accepted.
- [ ] The table is made by a command that can run again on a newer version of the rules, and the three missing blocks
      (`any_country_with_original_tag`, `all_country_with_original_tag`, `every_faction_member`) stand in the
      corrections.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "File structure", "Corrections".
- Decisions and facts: [Ready-made validators](03-ready-made-validators.md),
  [File structure rules](09-file-structure-rules.md).
