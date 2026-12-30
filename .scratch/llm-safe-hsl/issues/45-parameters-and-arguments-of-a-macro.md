# 45 - Parameters and arguments of a macro

Status: ready-for-agent
Type: task
Blocked by: 23

## What to build

A parameter is written `_x_`, and inside a string or a built name only `{_x_}` is replaced. An argument may be passed
by name after the ones passed by position, so the four `has_*_flag_days` macros leave the library. The order of files
and macros does not matter, and `GER->$m(FRA)` works in a condition.

The ten silent forms in the table of "Checks through macros" become errors. The script renames 13 parameters, puts
braces around 15, and replaces the four macros.

Waits for: "Errors in the new form".

## Acceptance criteria

- [ ] Each of the ten forms of that table is a test with its code: `macro-parameter`, `missing-braces`,
      `misplaced-defined`, `argument-count`; the one where a macro writes to a number belongs to the next macro
      ticket.
- [ ] An argument that was not given counts as not given in an inner macro too.
- [ ] `$has_country_flag(some_flag, _days_ = 30)` works.
- [ ] A macro that calls itself, also through others, gives `recursive-call` with the chain.
- [ ] A macro that nobody calls is legal.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Macros".
- Decisions and facts: [Checks through macros](15-checks-through-macros.md).
