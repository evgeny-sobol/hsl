# 44 - `raw` and other old forms leave

Status: ready-for-agent
Type: task
Blocked by: 42

## What to build

`raw` is an error that shows the form of HSL. The forms that were missing arrive: a list with one element, a list over
several lines, and the default of the game, `cost(x?50)`. A line that does nothing is an error.

`$GER` for a tag is an error that shows `GER`; `true`, `false`, `True`, `False` and `None` are errors with the right
line. The script converts every `raw` (186 and 264 lines) and every `$GER` (about 6100 and 9400 lines).

Waits for: "One set of comparison operators".

## Acceptance criteria

- [ ] `slots[political_advisor]` is a list with one element; `honor + 1`, a bare `honor` and `arr[].size()` on a line
      of their own give `dead-line`.
- [ ] `raw-in-source` shows the new form for a comparison, a block and a list.
- [ ] Blocks without a name and `rgb` get a message that says to write the file by hand as `.txt`.
- [ ] `GER->has_war_with(FRA)`, `GER in rivals[]` and `$rival_base(ENG)` work; `$GER` gives an error with a `write:`
      line.
- [ ] `python-word` covers the five words, `return` and `len()`.
- [ ] Every new error code has an entry in the error reference, and its wrong and right examples are tests.
- [ ] The script converts the copies of both mods, they build without an error, and the comparison with the reference
      shows, beside the differences allowed by earlier tickets, only these new ones: none.
- [ ] A mistake found in the mods is fixed in their old source by a commit of its own, or stands in "The old sources
      have no known mistakes" when the user has to decide; a deliberate case without a form stops the rule and goes to
      the user.

## Sources

- Specification: [spec.md](../spec.md), "Comparisons and arguments", "Chosen while writing this specification, not
  discussed".
- Decisions and facts: [Marking deliberate exceptions](11-marking-exceptions.md).
