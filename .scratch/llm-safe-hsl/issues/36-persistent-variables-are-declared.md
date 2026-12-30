# 36 - Persistent variables are declared

Status: ready-for-agent
Type: task
Blocked by: 33

## What to build

Persistent variables and arrays stand in `vars country:`, `vars state:` or `vars global:` with their kind, once per
project. A typo in a write or a read is an error with similar names. A write has `&`, a read has none. A global is
always read with `global.`, also a global of the game such as `global.threat`. Variables of the game and of a base mod
are known from the index and are not declared.

The script writes about 215 declarations with owner and kind from the uses, and removes `&` from reads. A kind it
cannot tell comes from the file of decisions. The kinds are recorded here and checked by "The kind of a value".

Waits for: "`THIS` and `PREV` leave the language".

## Acceptance criteria

- [ ] Case v2 fails with `unknown-name`, v1 with `missing-ampersand`, s5 and s6 with `missing-global`.
- [ ] `&honr += 1` is an error and not a new variable; `&x` for a temp and `&` on a read give `needless-ampersand`.
- [ ] A variable that only the game or the base mod sets can be read; declaring it is an error.
- [ ] A second declaration is an error that shows both.
- [ ] Shared declarations stand in the shared core, those of one mod in that mod.
- [ ] Names of persistent variables in the output are the same as before.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Variables", "Objects".
- Decisions and facts: [Scope model](05-scope-model.md), [Variable rules](06-variable-rules.md).
