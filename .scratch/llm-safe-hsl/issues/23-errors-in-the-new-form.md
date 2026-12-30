# 23 - Errors in the new form

Status: ready-for-agent
Type: task
Blocked by: 22

## What to build

Every error the compiler already knows is printed in the form of the prototype: `path:line:column: error[code]: ...`,
the line of the source with a caret, then `write:`, `similar:`, `names here:`, a list, or `why:`. One collector takes
the errors of the whole project, merges equal ones, orders them and prints the first 20 in full.

A syntax error hides the other checks of its top-level definition only, so one run reports several of them. No name of
the parser appears. The error reference begins here: one entry per code with a wrong example, the right one and the
reason, printed by `--explain`. Later tickets add their codes to it.

Waits for: "Reading and writing are separate stages".

## Acceptance criteria

- [ ] The samples of the prototype that need no index come out as shown there, among them `missing-colon` with its
      `write:` line.
- [ ] Two syntax errors in two definitions of one file are both reported; code that uses a broken definition gets no
      error of its own.
- [ ] Errors in a macro show `macro:` lines, one for each macro on the way.
- [ ] The same mistake with the same name is printed once with `also at:`; the 21st error is counted by code; `--all`
      prints everything.
- [ ] A failed build names `--explain` right before the verdict.
- [ ] A failure of the compiler is `error[internal]` with exit code 2 and says that it is a bug of HSL.
- [ ] Every old error has a code from the table of the specification: `missing-colon`, `syntax`, `math-in-comparison`,
      `chained-comparison`, `address-unknown` and so on; r1 fails with `math-in-comparison`.
- [ ] A test fails when a code has no entry, when a wrong example does not give exactly its code, or when a right
      example does not build.

## Sources

- Specification: [spec.md](../spec.md), "Errors and output", "Error codes", "Guide, reference and questions".
- Decisions and facts: [Error messages](10-error-messages.md).
