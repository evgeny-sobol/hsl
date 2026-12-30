# 34 - An effect in a named block says whose it is

Status: ready-for-agent
Type: task
Blocked by: 33

## What to build

Inside a block whose object has a name, every effect, every call of an own effect or of a macro with effects, and
every write needs an object: `c->`, `self->`, `c.&x`, `self.&x`. Without one the error shows both forms. Conditions
stay as they are, and so does a block without a name.

The script writes the name of the innermost block in front, because that is what the code means today: about 250
places in `_sandbox`.

Waits for: "`THIS` and `PREV` leave the language".

## Acceptance criteria

- [ ] `add_political_power(10)` in `for c in every_other_country():` gives `missing-owner` with the forms `c->` and
      `self->`.
- [ ] The rule holds for a write, a block such as `country_event:`, an own effect, a macro, and an `if` inside the
      named block.
- [ ] Conditions there, and effects in a loop without a name, build without an object.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Objects".
- Decisions and facts: [Trial of the new syntax](17-trial-of-the-new-syntax.md).
