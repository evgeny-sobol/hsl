# 31 - Objects have names

Status: ready-for-agent
Type: task
Blocked by: 18, 25, 28

## What to build

`self`, a loop variable, and a name given with `as` to any block that changes scope mean the same object at every
depth. The compiler writes the path of `THIS` and `PREV`. The names work in `.hsl`, in macros, in payloads (where a
navigation line can take `as`), and in the brackets of strings.

`THIS` and `PREV` stay legal in this ticket, so the sources of the mods build unchanged. A loop variable after a hop
that is no loop now means the object of the loop, which fixes a bug of today.

Waits for: "Tests in the console of the game"; "Folders and blocks decide what they hold"; "Payloads are checked where
they land".

## Acceptance criteria

- [ ] Case s1 builds, and the compiled script compares with the country of the loop.
- [ ] `self` is reached from three hops deep, through a loop, an arrow and a block with `as`; `c->` and `self->` both
      work there.
- [ ] `[self.GetTag]` and `[?c.honor]` in a string give the right path.
- [ ] A name bound again inside its block, or equal to a variable, a word of the game or a tag, gives `name-taken`;
      blocks side by side may reuse it.
- [ ] An outer name inside a block that no source describes gives `unknown-hop`.
- [ ] The path inside `PREV:` agrees with the console test.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none, unless the script of today
      had the wrong object: then the mod is fixed first.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Objects".
- Decisions and facts: [Scope model](05-scope-model.md).
