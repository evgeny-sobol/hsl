# 37 - Effects take parameters and give results

Status: ready-for-agent
Type: task
Blocked by: 18, 20, 36

## What to build

`slot, _ = weakest_slot(50)` calls a scripted effect with parameters, optional defaults and results. The compiler
writes the assignments before and after the call and works the arguments out before the hop of an arrow. Scripted
triggers have none.

The script turns the temps that a definition reads or gives back through its caller into parameters and results: 65
definitions in `_sandbox`, 69 in `_sandbox-r56`, 19 of them with a result. Two arrays that cross definitions,
`sandbox_cw_new_sides` and `eligible`, are left for "A temp belongs to its definition".

This stands on the first console test. If a temp does not survive a call, stop and ask the user.

Waits for: "Tests in the console of the game"; "Compare the output with five allowed differences"; "Persistent
variables are declared".

## Acceptance criteria

- [ ] Case r2 as an effect builds; on a scripted trigger parameters give `trigger-parameters`.
- [ ] A missing, extra or repeated argument gives `argument-count` with the header of the effect.
- [ ] `r->judge(honor)` with a persistent `honor` gives `ambiguous-owner` and offers `self.honor` and `r.honor`.
- [ ] An effect with parameters that calls itself, also through another one, gives `recursive-call` with the chain.
- [ ] A default is used when the argument is left out; `_` takes a result that is not needed.
- [ ] Results of nested calls and calls inside loops are right in the compiled script.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: assignments of parameters and
      results.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Variables".
- Decisions and facts: [Variable rules](06-variable-rules.md).
