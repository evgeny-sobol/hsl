# 11 - Marking deliberate exceptions

Label: wayfinder:grilling
Type: grilling
Status: resolved
Blocked by: 05, 06, 07, 08, 09, 15, 16

## Question

How does an author tell the compiler that a rejected construct is deliberate? Decide the syntax, how narrow the mark is
(one line, one check), whether it needs a reason, whether an unused mark is an error, what `raw` still bypasses, and
what keeps an agent from using the mark to silence a real mistake.

From "Variable rules": a variable that is read or written only inside `raw` is not seen by the checks for undeclared,
unset and unread names. Decide whether the compiler looks into `raw` for names.

From "Project index": a read of a flag that nobody sets needs a mark (`expelled_by_leader`). In shared code the flag may be
set in one mod only (`sandbox_ends_pact_group`), so the mark is unused in the other one. That must not be an error, even
if an unused mark is one elsewhere.

From "File structure rules": decide whether a repeated single field, and an effect in a block that the table wrongly lists as
triggers, can be marked in place, or whether the second one needs a correction.

From "Error messages": every mistake has a code in words (`error[unknown-name]`) that a mark can name. Decide whether a message
ever mentions the mark: an agent that reads "write this to silence it" may do so instead of fixing the mistake.

From "Reference for agents": `errors.md` has an entry for every error code. Decide whether an entry says that the mistake can
be marked as an exception, and when.

From "Whether to measure with an LLM": the author is mostly Sonnet 5.6 at low effort. Assume that it takes the shortest way to
a green build, so the mark must not be that way.

From "Checks through macros": a mistake in the body of a macro is reported once, at the body. Decide whether a mark in the body
holds for every call, and whether a mark at a call reaches into the macro.

From "Engine quirks": a mod cannot add corrections. When the list of HSL is wrong about a word of the game, the mark is the
only way to go on until HSL is corrected. Decide whether that is allowed.

## Answer

Settled with the user on 2026-12-30 in one round. There is no mark. The only deliberate exception that exists is a flag that
nobody in the project sets, and it gets a declaration. `raw` leaves the language.

```python
flags external:
  expelled_by_leader = "the penalty is planned, see Honor System in the GDD"
  sandbox_ends_pact_group = "only _sandbox-r56 sets it"
```

1. **No general mark**, and no option of the build that switches a check off. Every other mistake has a right form: declare the
   variable, write `x = 0`, give the object a name. A mark would be the shortest way to a green build. This replaces the
   decision made while charting, that a deliberate exception is marked in the source.
2. **External flags.** A flag or an `event_target` that the project reads and nobody sets is declared in `flags external:`, at the
   top level of any `.hsl` file, with a reason in words. The declaration holds for the whole project.
   - A declared flag that something sets after all is no error, because a shared file lands in both mods.
   - A declared flag that nobody reads is an error.
3. **`raw` is an error** that shows the HSL form. It would be a way around every check. HSL gets the forms that were missing:
   - a list with one element, `slots[political_advisor]`;
   - a list over several lines;
   - the default value of the game, `cost(x?50)`.

   Blocks without a name (`{ { ... } }`) and `rgb { ... }` have no form. A file that needs them is written by hand as `.txt`; the
   project index reads it.
4. **A line that does nothing is an error**: `honor`, `honor + 1`, `arr[].size()`. Today it disappears. `name[...]` on a line of
   its own is always a list.
5. **What an agent sees.** The message says that nobody sets the flag and lists similar names. It does not name
   `flags external:`. The entry in `errors.md` first says to set the flag where the thing happens, then that an external flag is
   a decision of the user: ask, do not declare it on your own.
6. **When HSL itself is wrong**, the build stands until its list of corrections has the entry, which is one line with a proof.
   Other users of HSL can edit the same file in their copy.

With this the smaller questions of the ticket are gone: how narrow a mark is, whether an unused one is an error, whether it
holds through macros, and what the compiler reads inside `raw`.

Details for the specification, chosen by the agent and not discussed:

- Clearing a flag (`clr_country_flag`) does not count as reading it.
- A flag is declared once per project, like a variable. A second declaration is an error.
- Two silent mistakes of today become tests: `slots[political_advisor]` and `honor + 1` compile to nothing.

Facts behind the decisions:

- Four flags are read by our sources and set by nobody: `expelled_by_leader` (both mods), `sandbox_ends_pact_group` (in
  `_sandbox`), `EST_vapsid_takeover` (in `_sandbox-r56`, Rt56 replaces the file that sets it) and
  `SPR_sent_volunteers_to_SPA_flag` (the game itself reads it and never sets it). `JAP_AI_RANDOM_COMMUNIST_2` is only cleared.
- The other checks were not run on the mods, so the first build may still find a deliberate case of another kind. Then this
  answer has to be looked at again; see "Migration of the mods".
- `raw` stands in 186 lines of `_sandbox` and 264 of `_sandbox-r56`: comparisons, plain blocks and lists. All have a form with the
  three additions of point 3 and the comparisons of "Comparisons".
- The game writes `x?50` mostly as the cost of a decision, blocks without a name in `ribbons`, `medals`, `doctrines`,
  `script_constants` and one event, `rgb` in `common/countries`. Our mods write none of them.
- No line of our sources is a one-element list or a bare value today.
