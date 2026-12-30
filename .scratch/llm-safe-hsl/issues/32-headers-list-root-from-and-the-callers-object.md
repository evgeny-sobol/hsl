# 32 - Headers list `ROOT`, `FROM` and the caller's object

Status: ready-for-agent
Type: task
Blocked by: 31

## What to build

A scripted effect or trigger that uses `ROOT` or `FROM` lists them in its header, `review(ROOT, FROM):`. One that
needs the object it was called from names it, `is_rival_of(viewer = PREV):`, and the call passes it. The compiler
checks every caller through all levels of calls, macros and hooks of the game. A call from a place without a country
`ROOT`, such as `on_startup`, is an error.

If the object at the call is another one than the argument says, the build fails; no hop is added. The script writes
the headers and the arguments of the calls in the copies.

Waits for: "Objects have names".

## Acceptance criteria

- [ ] Case s8 fails with `missing-header`; with the header, a caller that has another `ROOT` fails with
      `caller-object`.
- [ ] A chain of three effects reports the caller at the top, not the ones in between.
- [ ] A passed object that is not the caller's object gives `caller-object` with the names that would fit.
- [ ] The definitions that read the caller's object (19 in `_sandbox`, 21 in `_sandbox-r56`) have headers in the
      copies, and their calls, about 1470 for one of them, pass an argument.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Objects".
- Decisions and facts: [Scope model](05-scope-model.md).
