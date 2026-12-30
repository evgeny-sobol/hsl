# 24 - Unknown triggers and effects are errors

Status: ready-for-agent
Type: task
Blocked by: 23

## What to build

A name used as a trigger or an effect must exist: in the documentation of the installed game, in the scripts of the
game or a base mod, or in the project. `clear_country_flag(x)` gives `error[unknown-name]` with `similar:
clr_country_flag`.

This brings the index of the layers. The scripts of the game and the base mods are read once in several processes and
cached in a folder of the user, never in the mod; an entry is out of date when the size or the date of its file
changes. The project itself is read on every run, with its files written by hand, without generated files and nested
repositories. The file of corrections begins with the structure words that the documentation does not list; every
entry has a proof and the version of the game.

When the game is newer than the version HSL was checked with, the build prints one line and goes on.

Waits for: "Errors in the new form".

## Acceptance criteria

- [ ] Case n1 fails with `unknown-name` for both of its names.
- [ ] A trigger that only the documentation of the installed game knows is accepted; one that is gone from it is an
      error.
- [ ] A scripted effect of the base mod is known; one that the base mod hides with a file of the same path or
      `replace_path` is not.
- [ ] A changed file of the game renews the cache; a second build does not read the game again.
- [ ] An unknown name in an `.include` payload, in a macro body after substitution and in a condition is found as
      well.
- [ ] A correction without a proof or a version of the game fails the tests.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Project index", "Corrections".
- Decisions and facts: [What the engine documentation can prove](02-what-the-engine-documentation-can-prove.md),
  [Project index](07-project-index.md), [Engine quirks](16-engine-quirks.md).
