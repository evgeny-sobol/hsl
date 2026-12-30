# 39 - Reads without a write, and writes without a read

Status: ready-for-agent
Type: task
Blocked by: 18, 38

## What to build

A temp that is read where it may not be set is an error, also when only one branch or the body of a loop sets it. A
value that is written and never read is an error; `_` stands for one that is not needed. Reads in `.yml` files,
interface files, strings and arguments count.

A loop variable cannot be assigned inside its loop. An assignment to a temp inside `OR:` or `NOT:` of a trigger is an
error, unless the console test has shown that it is safe.

Waits for: "Tests in the console of the game"; "A temp belongs to its definition".

## Acceptance criteria

- [ ] A read after `if` without `else`, in the first pass of a loop, and after an `elif` chain with a gap gives
      `unset-temp` and says on which path.
- [ ] A variable that only a `.yml` file reads is not reported.
- [ ] `unread-value` finds loop variables and indexes that nobody reads; the script writes `_` for them (up to 57 in
      the compiled files).
- [ ] `loop-variable` and `temp-in-group` have tests in both directions.
- [ ] In a macro the check for unread values runs on the body and not on each call.
- [ ] The message of `unread-value` does not invite to add a `log` line only to read the value.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none beyond those of the ticket
      before.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Variables".
- Decisions and facts: [Variable rules](06-variable-rules.md),
  [Trial of the new syntax](17-trial-of-the-new-syntax.md).
