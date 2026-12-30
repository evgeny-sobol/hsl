# 43 - A variable in an argument

Status: ready-for-agent
Type: task
Blocked by: 41

## What to build

An argument that wants a country or a state takes the name of a variable or an element of an array:
`has_war_with(rival)`, `target(rivals[0])`. The compiler writes `var:x` where the table, a script of a lower layer or
a correction shows it, and otherwise enters the object and comes back. `var:` in an argument is an error with the line
without it.

An argument that wants a number takes a variable only where a source shows it. Otherwise the message says that it
takes a written number.

Waits for: "The kind of a value".

## Acceptance criteria

- [ ] Case a1 builds in a form that the game takes, with `partner = self`.
- [ ] Both ways of writing are tested: a trigger that is known to take `var:x`, and one that is not.
- [ ] The way through the object works inside a condition, inside a block with fields and below two hops.
- [ ] `var-in-argument` and `needs-number` have the lines of the specification; neither message mentions corrections.
- [ ] The script drops `var:` in arguments; detours written by hand stay as they are.
- [ ] Where the mods write `var:` today and no source shows it (`has_guaranteed` 42 times), a test in the console
      decides: it works and gets a correction with that proof, so the output stays the same, or it does not and the
      old source of the mod is fixed first.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Comparisons and arguments", "Corrections".
- Decisions and facts: [Engine quirks](16-engine-quirks.md).
