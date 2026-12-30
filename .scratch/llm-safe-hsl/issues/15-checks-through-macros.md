# 15 - Checks through macros

Label: wayfinder:grilling
Type: grilling
Status: resolved
Blocked by: 05, 06, 07

## Question

How does the compiler check code that comes out of a macro? Decide:

- whether a macro says what a parameter expects (a value, a name to write to, a tag, an id, a block), so that a number
  where a name to write to is wanted is an error, or whether the compiler works it out from the body. No such mistake
  is on record: `$add_tyranny(15)` only reads the number and works ("Comparisons");
- whether the body is checked once on its own, on each expansion, or both, and what happens to a macro that nobody calls;
- whether an error points at the call, at the line in the body, or at both, also for a macro inside a macro;
- whether the unused, the missing and the extra argument are errors.

Already settled: a macro sees its parameters, its own names and `self` ("Scope model", point 9); its temps are its own, and
a result comes back through a parameter that received a name ("Variable rules", points 8 and 11); a name built from a
parameter is checked after substitution ("Project index", point 6).

From "Comparisons": two numbers that meet after substitution are compared by the compiler, and a branch that cannot run
is dropped. Decide whether the dropped branch is still checked.

From "Error messages": the first line of an error points at the line that has to change, and a `macro:` line shows the other
place. Decide when the call is at fault and when the body of the macro is, and that a mistake in a body is reported once and
not for every call.

## Answer

Settled with the user on 2026-12-30 in one round. The body of a macro is checked once on its own and every call after
substitution; the compiler reads from the body what a parameter expects.

```python
# Today                                          # New HSL
macro clamp_temp_variable(_var_, _lo_, _hi_):    # gone, the call says what is written:
$clamp_variable(honor, -100, 100)                $clamp_variable(&honor, -100, 100)
$clamp_temp_variable(x, 0, 1)                    $clamp_variable(x, 0, 1)

log("#sandbox _event_ [?months_elapsed]")        log("#sandbox {_event_} [?months_elapsed]")
$has_country_flag_days(some_flag, 30)            $has_country_flag(some_flag, _days_ = 30)
```

1. **What a parameter expects** is worked out from the body, also through macros that the body calls: `has_war_with(_x_)`
   wants a country, `_x_ = 1` a name to write to. The header says nothing about it; the kinds of 388 parameters written by
   hand could be wrong themselves. A body that wants two things of one parameter that cannot both be true is an error in
   the body.
2. **The body is checked once on its own**, also when nobody calls the macro: names, variables, `defined`, structure. A
   mistake that does not depend on an argument points at the line of the body and is printed once.
3. **Every call is checked after substitution.** When an argument, the object or the place does not fit, the error points at
   the call, and `macro:` lines show the way to the line in the body, one for each macro in between.
4. **A macro in a wrong place is one error**, not one for every line of its body: "`$add_honor` holds effects, `available`
   takes triggers".
5. **When all calls fail in the same line of the body**, and at least two of them differ, the body is at fault. It is one
   error at that line. This covers a typo beside a parameter: `LocKey_is_frend_of_{_country_}_tt`.
6. **A macro that writes to a variable of the caller** shows it in the call: `&honor` for a persistent variable, the plain
   name for a temp. This is point 2 of "Variable rules". The body writes the parameter without `&`, and the compiler
   picks the form of the game. A number, a missing `&` and a needless `&` are errors. `$clamp_temp_variable` goes away.
7. **A parameter of a macro is always written `_x_`**, so it cannot equal a word of the game or of a text. Parameters of
   scripted effects keep plain names.
8. **Inside a string or a built name only `{_x_}` is replaced.** An unknown name in such braces is an error, and so is a
   parameter without braces in a string.
9. **Arguments.** A missing and an extra argument stay errors. New errors: a parameter that the body does not use, one name
   for two parameters, a default that names another parameter. An argument may be passed by name, after the ones passed
   by position. The four `has_*_flag_days` macros of the library go away, because they exist only to skip arguments.
10. **Optional parameters.** `defined(...)` takes only a parameter of the same macro and does not mix with other conditions.
    A parameter with the default `null` is an error outside its `if defined(...)`. One that was not given and is passed on
    counts as not given in the inner macro too.
11. **A branch that is dropped at a call** (`if defined`, two numbers) is checked with the body, not for that call. Otherwise
    `if _slot_ < 2:` would report lines that never run for slot 2.
12. **A macro that nobody calls is no error.** The core is shared, and each mod calls only a part of it.
13. **The order of files and macros does not matter.** A macro that calls itself, also through others, is an error that shows
    the chain.
14. **Macros that work as a group** (`$limited_antagonism_init`, `_into`, `_finish`) declare their common temps in `vars chain:`.
    Passing them as arguments would add up to five names to each call. Without the declaration the read in the next macro
    is an error: the temp is not set.

Details for the specification, chosen by the agent and not discussed:

- The result of a check is kept per macro, arguments, kind of object and place, or 45,815 calls would be checked one by one.
- `GER->$m(FRA)` works as a statement today and fails to parse in an `if`, where `$m(FRA)` alone works. It should work there.
- An ordinary macro still refuses an arithmetic argument, because a trigger has no temp to put it in. The message shows the
  line that assigns it first.

Facts behind the decisions:

- 278 macros are known to each mod: 96 of the library, 141 of the core, 41 of the mod. The sources call them 23,399 times in
  `_sandbox` and 45,815 times in `_sandbox-r56`; `$ai_sandbox_modifier` alone 11,188 and 23,016 times. Macros call macros up
  to 6 levels deep.
- 11 macros of the core have no call in `_sandbox`, 14 in `_sandbox-r56`, and about 77 of the library.
- 375 of 388 parameters are written `_x_`. 15 stand in a string without braces, 5 names are built with braces. 6 parameters
  are written to by an assignment. No parameter is unused, and no optional parameter is passed on.
- Two calls in the core clamp a persistent variable of the caller, and neither has `&`. `&` in an argument fails today when
  the macro assigns to the parameter, although `ReadMe.md` shows `$clamp_variable(&var, min, max)`.
- `_sandbox_scale.hml` got its name only to be loaded before `macros.hml`.

These compile without an error today. They are not in the catalogue, because none is on record as a real mistake; the
specification takes them as tests:

| Source                                                | Output today                              |
|-------------------------------------------------------|-------------------------------------------|
| `if defined(_dyas_):`, a typo                         | the branch is gone                        |
| `if defined(_d_) and is_ai():`                        | `defined = null` in the `.txt`            |
| an optional parameter outside `if defined`            | `days = null`                             |
| an optional parameter passed on                       | `days = null`                             |
| `LocKey_{_cc_}_tt`, `log("a _evnt_ b")`, typos        | the typo stays in the text                |
| a parameter `low` and `log("too low")`                | `log = "too 3"`                           |
| a parameter `days` and `days(days)`                   | `3 = 3`                                   |
| `$m(5)` where the macro writes to the parameter       | `set_temp_variable = { 5 = 1 }`           |
| a parameter that is not used, or declared twice       | one value is lost                         |
| a default that names another parameter, `_b_ = _a_`   | `x = _a_`                                 |
