# 29 - `else` without `if`, and double definitions

Status: ready-for-agent
Type: task
Blocked by: 25

## What to build

`elif` and `else` belong to the `if` or `elif` right before them at the same indent; blank lines and comments may
stand between. Anything else is an error, also `else` after a loop. Navigating into an `else` of vanilla stays legal.

A definition that the project writes twice is an error that shows both places, in one file or in two. Containers may
repeat, and two definitions of one name inside them are found.

Waits for: "Folders and blocks decide what they hold".

## Acceptance criteria

- [ ] Case f3 fails with `else-without-if`, case f6 with `duplicate-name`.
- [ ] `else` after `for` and `while` is an error.
- [ ] Two `ideas:` blocks are legal, two ideas with one name in them are not.
- [ ] `check_if_else.py` of the mods finds nothing that the compiler does not find.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "File structure".
- Decisions and facts: [File structure rules](09-file-structure-rules.md).
