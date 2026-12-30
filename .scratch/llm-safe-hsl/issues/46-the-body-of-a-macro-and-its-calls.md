# 46 - The body of a macro and its calls

Status: ready-for-agent
Type: task
Blocked by: 38, 41, 44, 45

## What to build

The body of a macro is checked once on its own, also when nobody calls it, and an error there is printed once. The
compiler works out from the body what each parameter expects, also through inner macros. Every call is checked after
substitution; an error points at the call and shows the way to the line in the body.

A macro that writes to a persistent variable of the caller gets it as `&x`, a temp as `x`. `$clamp_temp_variable`
leaves the library. The results are kept per macro, arguments, kind of object and place, because `_sandbox-r56` has
45,815 calls.

Waits for: "A temp belongs to its definition"; "The kind of a value"; "`raw` and other old forms leave"; "Parameters
and arguments of a macro".

## Acceptance criteria

- [ ] A typo in a body is reported once at the body, also when 100 calls exist or none.
- [ ] A state where the body wants a country gives `wrong-kind` at the call with `macro:` lines, through two macros.
- [ ] When all calls fail in one line of the body and at least two differ, the error points at the body.
- [ ] A macro with effects in `available` is one error, `macro-place`.
- [ ] A missing and a needless `&`, and a number where the body writes, are errors at the call.
- [ ] A body that wants two things of one parameter gives `macro-parameter`; a branch that is dropped is checked with
      the body only.
- [ ] A build of either mod takes no longer than the full build of today.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Macros".
- Decisions and facts: [Checks through macros](15-checks-through-macros.md).
