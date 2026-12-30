# 30 - An address names one block, and a single field stands once

Status: ready-for-agent
Type: task
Blocked by: 18, 20, 28

## What to build

An address that fits several blocks is an error that lists them with their numbers and lines. A number carries the
count, `else_if[5 of 6]:`, counted in the file of the lower layer before any change, so a patch that adds a block
fails the build. An attribute that fits several blocks is an error.

A field that may stand once and is written twice is an error, also when `+x:` adds the second one; the message offers
`x:`. Repeats that vanilla itself has are not reported.

The script writes numbers and counts, and turns `+x:` into `x:` where the block has an `x`. The result must do in the
game what the sources do today, which the console tests have shown. If the second block does nothing today, tell the
user: this is a mistake of the mod.

Waits for: "Tests in the console of the game"; "Compare the output with five allowed differences"; "Payloads are
checked where they land".

## Acceptance criteria

- [ ] A changed count gives `address-count` and says how many blocks there are now; several fits give
      `address-ambiguous`.
- [ ] `+completion_reward:` in a focus that has one gives `repeated-field` with a `write:` line; `+modifier:` stays
      legal.
- [ ] The copies use the new addresses: 33 and 61 places without a selector and 67 and 44 numbered ones were counted
      before.
- [ ] About 351 and 428 `completion_reward` and 134 `ai_will_do` are converted as the console tests demand.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: merged blocks.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "File structure", "Moving the mods".
- Decisions and facts: [File structure rules](09-file-structure-rules.md),
  [Migration of the mods](12-migration-of-the-mods.md).
