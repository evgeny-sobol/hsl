# 38 - A temp belongs to its definition

Status: ready-for-agent
Type: task
Blocked by: 37

## What to build

A temp is private to one definition, one macro, or one block that the game starts. The compiler gives it a name of its
own in the output, also in strings such as `[?i]`. An effect that is called in a loop cannot change the index of the
loop. A temp array is emptied at the start of its definition.

`vars chain:` declares what a chain of effects or a group of macros shares on purpose. Its name is kept and it is not
emptied. The script declares `sandbox_cw_new_sides`, `eligible` and the temps of the macro groups, and passes about 20
temps that macros read from their caller as arguments. It reports every temp array that a definition reads and does
not fill, because emptying it would change its meaning.

Waits for: "Effects take parameters and give results".

## Acceptance criteria

- [ ] Case v3 builds, and the two loops use different temps.
- [ ] The names in the output are the same from build to build and tell which definition they belong to.
- [ ] A chain variable as a loop variable is an error; a private temp that a called definition of a lower layer also
      uses gives `shared-temp`.
- [ ] A definition that needs an array of its caller without `vars chain:` is found.
- [ ] Two macros of a group share a declared temp; without the declaration the read is an error.
- [ ] `check_loop_temps.py` of the mods finds nothing.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: other names of temps, emptied
      temp arrays, assignments of parameters and results.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Variables", "Macros".
- Decisions and facts: [Variable rules](06-variable-rules.md), [Checks through macros](15-checks-through-macros.md),
  [Trial of the new syntax](17-trial-of-the-new-syntax.md).
