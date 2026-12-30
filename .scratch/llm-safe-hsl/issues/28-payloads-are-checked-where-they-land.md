# 28 - Payloads are checked where they land

Status: ready-for-agent
Type: task
Blocked by: 25

## What to build

Every line that an `.include` adds must be legal in the block of the vanilla file where it lands.
`+completion_reward:` directly under `focus_tree` is an error whose `lands in:` line names that block. Vanilla text
around our lines is not checked.

The compiler follows the blocks of the lower layer on the way to the payload, so it knows the kind of object there and
whether the game sets `ROOT` and `FROM`. Later tickets use this for names.

Waits for: "Folders and blocks decide what they hold".

## Acceptance criteria

- [ ] Case f4 fails with `wrong-block` and shows where the payload landed.
- [ ] A mistake in the vanilla text of the block is not reported.
- [ ] An address that fits nothing gives `address-unknown` with the blocks that exist; so does an `.include` without a
      source.
- [ ] A name of an `.include` whose case differs from its source gives `file-name`; a `.yml` file without a BOM gives
      `missing-bom`.
- [ ] An unchanged payload in many places is checked once for each kind of place, and the build stays within the time
      of today.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "File structure", "Objects".
- Decisions and facts: [Scope model](05-scope-model.md), [File structure rules](09-file-structure-rules.md),
  [Error messages](10-error-messages.md).
