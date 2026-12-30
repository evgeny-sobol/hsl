# 35 - A trigger on the wrong kind of object

Status: ready-for-agent
Type: task
Blocked by: 33

## What to build

A trigger or an effect that works on countries is an error on a state, and the other way round. The kind of every
named object is known from the table: the kind of the starting object of a file, where each block leads, and what each
trigger supports. The message says what the object is and lists the names in reach that have the right kind.

When the kind is unknown, as for `var:x`, nothing is checked here.

Waits for: "`THIS` and `PREV` leave the language".

## Acceptance criteria

- [ ] A country trigger inside `any_owned_state` gives `wrong-kind`.
- [ ] The kind of `self` is right in a focus, an event of a state, a decision, a hook and a payload.
- [ ] A trigger that works on several kinds is legal on each of them; one without a documented scope is not checked.
- [ ] A scripted effect that is called on a country and on a state is checked for both.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Objects".
- Decisions and facts: [Scope model](05-scope-model.md).
