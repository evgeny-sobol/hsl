# 42 - One set of comparison operators

Status: ready-for-agent
Type: task
Blocked by: 18, 20, 41

## What to build

`<`, `>`, `<=`, `>=`, `==` and `!=` work for variables, for triggers with a value and, the last two, for objects. The
compiler writes the form of the game: the trigger, a `NOT` of the opposite, `check_variable`, `tag` or `state`.
Arguments inside the block of a trigger are compared as arguments.

What cannot be compared gets an error with the right line: a yes/no trigger, a trigger with a name, a bare variable as
a condition, `null` for a variable. An object that is provably related to itself is an error in comparisons and in
every trigger and effect that relates two objects, except those in the corrections.

The script replaces `$compare`, `$has_stability`, `$date`, `raw` comparisons and `X->tag(Y)`, and the macros leave the
standard library.

Waits for: "Tests in the console of the game"; "Compare the output with five allowed differences"; "The kind of a
value".

## Acceptance criteria

- [ ] Cases c1 and s4 (written with `self`) build with the right form of the game; `>=` on a trigger is a `NOT` of
      `<`.
- [ ] `is_ai() == true`, `is_ai == true` and `has_government == fascism` give `trigger-compared`, `rival != null`
      gives `null-comparison`, each with a `write:` line.
- [ ] `r->has_war_with(r)` and `self == self` give `same-object`; `original_tag(self)` is legal.
- [ ] Two numbers in ordinary code give `constant-comparison`; in a macro the branch that cannot run is dropped.
- [ ] `==` of a trigger with a number does what the console test allows.
- [ ] `5 > honor` is turned around; `<` between objects is an error.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: comparisons of two numbers that
      are gone.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Comparisons and arguments".
- Decisions and facts: [Comparisons](08-comparisons.md).
