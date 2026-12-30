# 33 - `THIS` and `PREV` leave the language

Status: ready-for-agent
Type: task
Blocked by: 32

## What to build

The script replaces every `THIS` and `PREV` in the copies by a name, in `.hsl`, `.hml` and `.include` files and in
strings: about 2600 uses in `_sandbox` alone. Where a block has no name yet it gets `as` with a name made from the
block; a name that reads badly is set in the file of decisions. A macro that used an object of its caller gets it as
an argument.

Then both words are errors in every source. The message lists the names that can be used at that place. The only
`PREV` left is the one in a header.

Waits for: "Headers list `ROOT`, `FROM` and the caller's object".

## Acceptance criteria

- [ ] Case s2 fails with `this-in-source`, both s3 cases and s7 with `prev-in-source`; s4 as it stands fails with
      `this-in-source`.
- [ ] `names here:` lists exactly the objects that are in reach, with what they are.
- [ ] `[THIS.GetTag]` in a string is found.
- [ ] No `THIS` and no `PREV` is left in the copies outside headers and comments.
- [ ] Ten converted places in different kinds of files were read by eye and the names make sense.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Objects".
- Decisions and facts: [Scope model](05-scope-model.md), [Migration of the mods](12-migration-of-the-mods.md).
