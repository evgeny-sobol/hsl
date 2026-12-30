# 10 - Error messages

Label: wayfinder:prototype
Type: prototype
Status: resolved
Blocked by: 04

## Question

What should an error look like so that an agent fixes it on the first attempt? Build rough samples for about five
mistakes from the charting notes and compare them with today's output, which shows Lark token names, has no line number
for transformer errors and stops at the first error in a file. Decide the content, the format, whether there is a
machine-readable form, how many errors one run reports, and what the output of a clean build is.

From "Project index": an unknown name lists similar names, and a build with any error changes no `.txt`. The output must
say so. A clean build may still print one line about a game that is newer than the table, and `--without-game` lists what
was not checked.

From "Comparisons": `is_ai == true`, `has_government == fascism`, `if honor:`, `rival != null` and `0 < x < 5` get errors that
show the corrected line. They are good samples for the prototype.

From "File structure rules": `+completion_reward:` in a block that has one offers `completion_reward:`, an address that fits
several blocks lists them with their numbers and lines, a changed count (`else_if[5 of 6]`) shows how many there are now,
and a payload outside its block (case f4) names the block where it landed. The last one is a good sample.

## Answer

Settled with the user on 2026-12-30 in one round, on the samples in
[the prototype](../prototype/error-messages.md) (form B there).

```
common/national_focus/soviet.include:2938:70: error[missing-colon]: `if` needs `:` at the end of the line
      if not has_completed_focus(SOV_the_rightful_heir_to_the_empire)
                                                                     ^
  write: if not has_completed_focus(SOV_the_rightful_heir_to_the_empire):
```

1. **Form.** An error is a short block: `path:line:column: error[code]: what is wrong`, then the line of the source with
   a caret, then the hints. The first line makes sense alone and holds the word "error", because agents filter the output.
   There is no JSON form; the fixed shape of the first line is enough for a program.
2. **Hints.**
   - `write:` shows the corrected line, and only when there is exactly one right correction. A guess would be pasted
     without thought and become a silent mistake.
   - Otherwise the alternatives are listed: `similar:` with up to three names, `names here:` with the objects that can be
     used, or the blocks that fit an address, with their numbers and lines.
   - `why:` stands only where the rule is not obvious, for example `rival != null`.
   - Names of Lark tokens and grammar rules never appear.
3. **Code.** Every kind of mistake has a fixed code in words: `unknown-name`, not `E0412`. The check of the catalogue uses
   it to see that a case is rejected for the right reason; the reference can refer to it.
4. **Place.** The first line always points at the line of our source that has to change, in the numbering of that file. The
   other place gets a line of its own: `lands in:` names the block of the lower layer where a payload landed, `macro:` the
   line inside the macro. "Checks through macros" decides when the macro is at fault and when the call is.
5. **Number of errors.** A run collects the errors of the whole project and prints the first 20 in full.
   - Syntax errors: one per top-level definition. The other checks of that definition are skipped, but its name counts as
     known, so it causes no false errors elsewhere.
   - The same mistake with the same name is printed once, with a list of the other places (`also at:`).
   - The rest is counted by code. `--all` prints everything.
6. **End of a run.** The last line is always the verdict: `failed: 51 errors in 6 files, no .txt was changed` or
   `ok: 371 files checked, 3 written, 1 removed`. A clean build prints that line, the removed files and the rare notes of
   "Project index" (the game is newer than the table, what was not checked). `--verbose` lists all files. Everything goes to
   stdout, without colours when it is not a terminal. Paths start at the root of the mod and use `/`.
7. **Exit codes**: 0 is a clean build, 1 is errors in the sources, 2 is a build that could not run: no game, a wrong
   `hsl.toml`, a failure of the compiler. The last one is `error[internal]` and says "this is a bug of HSL", so that an
   agent does not rewrite correct code.

Details for the specification, chosen by the agent and not discussed:

- Syntax errors are printed first, then the rest by path and line.
- A partial build (`--without-game`) ends with `partial:` and never with `ok:`.
- A file outside the mod, such as the macros of HSL, is shown with its full path.
- The list of codes is part of the specification, and every case of the catalogue gets the code that it expects.

Facts behind the decisions:

- A line number in an `.include` counts from the start of the payload: a missing `:` in line 2938 of `soviet.include` is
  reported as "line 2, column 64". A wrong address and an unknown macro have no line at all. The same is true for every error
  of the transformer in an `.hsl` file.
- Line continuations are joined before the parser runs, so the line numbers after them are too small in an `.hsl` file too.
  Tested: after two continuations a mistake in line 6 is reported in line 4.
- The session logs of the mod hold 186 calls of the compiler by agents: 77 kept only the first or last lines, 29 only lines
  with "error", 71 the whole output, 9 something else.
- A full build of `_sandbox` prints 382 lines.
- Several syntax errors in one run are cheap: 62 files of `_sandbox` cut into 602 top-level pieces gave no false error and
  took the same time as the whole files (1.0 s).
- Evidence for the content comes from "What helps LLMs write correct code": listing the valid alternatives helps most, a
  location alone little, JSON against prose makes no difference. It comes from one study of a text game. Nothing is known
  about one error against many, so the limit of 20 is a guess.
