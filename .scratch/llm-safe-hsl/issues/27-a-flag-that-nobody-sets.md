# 27 - A flag that nobody sets

Status: ready-for-agent
Type: task
Blocked by: 26

## What to build

Reading a flag or an `event_target` that nothing in the layers sets is an error with similar names. A deliberate one
is declared in `flags external:` with a reason, once per project, at the top level of any `.hsl` file.

The message does not name this block. The entry of the error reference does; it says to set the flag where the thing
happens, and that an external flag is a decision of the user: ask, do not declare it.

Waits for: "Unknown ids are errors".

## Acceptance criteria

- [ ] A flag that is only read gives `unset-flag`, and the text of the message does not contain `flags external`.
- [ ] Clearing a flag does not count as reading or setting it; of `flag@FROM` the part before `@` is checked.
- [ ] A declared flag passes, also when something sets it after all; a declared flag that nobody reads gives
      `unused-declaration`; a second declaration is an error.
- [ ] The four external flags of the mods stand in the file of decisions with reasons that the user has confirmed.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Comparisons and arguments".
- Decisions and facts: [Project index](07-project-index.md),
  [Marking deliberate exceptions](11-marking-exceptions.md).
