# 40 - Enums replace magic numbers

Status: ready-for-agent
Type: task
Blocked by: 36

## What to build

`enum Phase: idle = 0, crisis = 1, peak = 2` declares words with their numbers, a variable of this kind takes only
`Phase.peak`, and the output has the number. `match` works with the words.

The script replaces the bare numbers of the variables of the arcs (`sandbox_scenario`, `sandbox_target_variant`,
`sandbox_scenario_phase`, compared about 800 times). The user chooses the words; they stand in the file of decisions.
The numbers stay as they are, or saved games break.

Waits for: "Persistent variables are declared".

## Acceptance criteria

- [ ] Case v4 fails with `bare-word`.
- [ ] A bare number, a bare word and a word of another enum are errors for such a variable, in a comparison, an
      assignment, an argument and `case`.
- [ ] A declaration without written numbers, or with a number or a word twice, is an error.
- [ ] `0` is legal only when the enum has a word for it, and then written as the word.
- [ ] The numbers in the output are the same as before.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Variables".
- Decisions and facts: [Variable rules](06-variable-rules.md).
