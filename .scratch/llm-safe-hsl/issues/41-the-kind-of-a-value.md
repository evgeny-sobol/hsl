# 41 - The kind of a value

Status: ready-for-agent
Type: task
Blocked by: 35, 37, 40

## What to build

Every declared variable, parameter and result has a kind: `number`, `country`, `state`, `token` or an enum. A temp
takes its kind from its assignments. Mixing them is an error: `var:x` on a number, arithmetic on a country, a country
where a state is wanted, a variable of a country read on a state.

`0` stays legal for a country and means nobody. An unknown kind is not checked. `var:rival as r:` gives `r` the kind
of the variable, so its triggers are checked too.

Waits for: "A trigger on the wrong kind of object"; "Effects take parameters and give results"; "Enums replace magic
numbers".

## Acceptance criteria

- [ ] Each of the mixtures above gives `wrong-kind` and names both kinds and where they come from.
- [ ] A parameter without a kind takes it from its calls; two calls with different kinds are reported at the call.
- [ ] `rival = 0` and `rival != 0` are legal for a country.
- [ ] The kinds of the 127 variables and 88 arrays of the copies hold without an exception, or the user has decided.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Variables".
- Decisions and facts: [Variable rules](06-variable-rules.md).
