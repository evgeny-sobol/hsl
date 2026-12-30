# LLM-safe HSL

Status: ready-for-agent

Made on 2026-12-30 from [the map](map.md). The facts and the rejected alternatives stand in the tickets, which are linked
where they apply. The words of `CONTEXT.md` are used as defined there.

## Problem Statement

Most HSL is written by LLM agents, and from now on mostly by a small model (Sonnet 5.6 at low effort). The compiler lets
through almost every mistake they make. Of the 24 kinds of mistakes in the [catalogue](catalogue/README.md), 22 compile
today without a word.

The worst of them are silent mistakes. A `PREV` with the wrong number of steps, a variable read without `global.`, or an
effect called on the wrong country is valid script for the game. Nothing reports it, a feature is dead or wrong, and
somebody finds it weeks later in a playtest. One such mistake stood in 382 focuses.

When the compiler does report something, it often does not help. The line number may be wrong or missing, the message names
tokens of the parser, only the first error of a file is shown, and the good files are written while the broken one stays
old. There is no text that tells an agent how the language works, so agents read the source of the compiler.

## Solution

HSL 0.2.0 is a stricter version of the same language. An agent reads one short guide, writes code in which every game object
has a name, and builds. The compiler knows the game, the base mods and the whole project. It rejects or makes impossible
every mistake of the catalogue, shows the right line of our source, and offers the correction when there is exactly one.
A build with an error changes nothing.

Suspicious code is an error. There is no way to silence a check.

Old code does not get a new meaning: a project for HSL 0.1 is refused as a whole. A script moves the shared core and both
mods to the new form in one session, and a tool proves that the compiled script changed only in five named ways.

## User Stories

Writing code:

1. As an agent, I want every country and state to have a name that never changes its meaning, so that I do not count the
   steps of `PREV`.
2. As an agent, I want `THIS` and `PREV` to be errors that list the names I can use, so that I learn the right form at once.
3. As an agent, I want to name the object of any block with `as`, so that I can refer to it from deeper code.
4. As an agent, I want `self` to mean the object on which my definition began, so that I can reach it from any depth.
5. As an agent, I want an effect inside a named block to say whose it is, so that it does not land on the wrong country.
6. As an agent, I want a scripted effect that uses `ROOT` or `FROM` to list them in its header, so that every caller is
   checked.
7. As an agent, I want a scripted trigger to name the object of its caller, so that I can compare two countries without
   `PREV`.
8. As an agent, I want a loop variable to keep its meaning after any hop, so that a country is not compared with itself.
9. As an agent, I want to pass parameters to a scripted effect and take results back, so that I do not share temps by name.
10. As an agent, I want my temps to be invisible to the effects I call, so that a loop index is not overwritten.
11. As an agent, I want a temp array to be empty at the start of my definition, so that old values do not leak into it.
12. As an agent, I want a typo in the name of a variable to be an error with similar names, so that it does not read 0.
13. As an agent, I want a write to a persistent variable to need `&`, so that I notice when a name is already taken.
14. As an agent, I want a read of a temp that is not set on every path to be an error, so that I do not rely on 0.
15. As an agent, I want words for the values of a variable, so that I do not have to know what `== 3` means.
16. As an agent, I want one set of comparison operators for variables, triggers and objects, so that I do not have to know
    the forms of the game.
17. As an agent, I want `is_ai() == true` and `rival != null` to be errors with the right line, so that I can paste it.
18. As an agent, I want to pass a variable where a trigger wants a country, so that I do not have to know where the game
    accepts `var:`.
19. As an agent, I want an effect in a trigger block, or a field that a block does not have, to be an error, so that the game
    does not drop it silently.
20. As an agent, I want an `else` without its `if` to be an error, so that a branch does not disappear.
21. As an agent, I want a definition in the wrong folder to be an error, so that it exists in the game.
22. As an agent, I want a line that does nothing to be an error, so that I see that I meant something else.
23. As an agent, I want an HSL form for lists and defaults that needed `raw`, so that no line escapes the checks.
24. As an agent, I want a macro call to show with `&` that it writes to my variable, so that I see the write.
25. As an agent, I want to pass a macro argument by name, so that I can skip optional ones.

Changing files of the game:

26. As an agent, I want every line I add in an `.include` to be checked in the block where it lands, so that a wrong indent
    fails the build.
27. As an agent, I want `+x:` to be an error when the block already has its only `x`, so that I do not create a second one.
28. As an agent, I want an address that fits several blocks to list them with numbers and lines, so that I can choose.
29. As a mod author, I want a numbered address to carry the count of the blocks, so that a patch of the game breaks the build
    and not the mod.
30. As a mod author, I want the vanilla text around our lines to stay unchecked, so that I do not get errors about code that
    is not mine.

Errors and questions:

31. As an agent, I want an error to point at the line of my file, also after line continuations and inside a payload, so that
    I open the right place.
32. As an agent, I want the corrected line only when there is exactly one, so that I do not paste a guess.
33. As an agent, I want all errors of the project in one run, so that I do not build once for each of them.
34. As an agent, I want the last line to be the verdict, so that I know the result when I keep only the end of the output.
35. As an agent, I want a failure of the compiler to say that it is a bug of HSL, so that I do not rewrite correct code.
36. As an agent, I want `--explain` with an error code, so that I see a wrong and a right example.
37. As an agent, I want `--find` with a name, so that I learn what it is, where it works and which arguments it takes.
38. As an agent, I want one guide that I can read whole, so that I know the language before my first line.
39. As a mod author, I want the shared rule of the mods to name the guide, so that every agent reads it.

Building:

40. As a mod author, I want one short command for a build, so that paths stand in one file and not in every rule.
41. As a mod author, I want a build with an error to write nothing, so that the game never loads a mix of two versions.
42. As a mod author, I want names of the game, of Road to 56 and of my project to be checked, so that an unknown event, focus,
    flag or tag is found at once.
43. As a mod author, I want a new trigger of a patch to work at once, so that I do not wait for HSL.
44. As a mod author, I want a name that a patch removed to be an error, so that I find the dead code.
45. As a mod author, I want only the files that changed to be written, so that the output stays easy to follow.
46. As a mod author, I want to declare a flag that nobody sets with a reason, so that the exception is visible and rare.
47. As a mod author, I want an agent to ask me before it declares such a flag, so that a typo is not hidden.
48. As a mod author, I want a partial build without the game to say what it did not check, so that I do not trust it too much.
49. As a mod author, I want the watcher to work as the compiler does, so that both give the same result.

Keeping HSL true:

50. As the maintainer of HSL, I want knowledge about the game to be data with a proof, so that no rule about a single word
    hides in the code.
51. As the maintainer of HSL, I want a command that compares the table with the installed game, so that I see what a patch
    changed.
52. As the maintainer of HSL, I want every example of the guide and of the error reference to be tested, so that they never lie.
53. As the maintainer of HSL, I want every case of the catalogue to be a test with its error code, so that no old mistake
    comes back.
54. As the maintainer of HSL, I want a bug of a mod that the language caused to become a new case, so that the catalogue grows
    with real work.

Moving the mods:

55. As a mod author, I want a script to convert the core and both mods, so that nobody edits hundreds of files by hand.
56. As a mod author, I want to go on changing the mods until the day of the switch, so that the work on HSL does not stop them.
57. As a mod author, I want a proof that the compiled script changed only as intended, so that the switch breaks nothing.
58. As a mod author, I want the switch to change no behaviour, so that a problem after it has one possible cause.
59. As a mod author, I want my design checks to say how many places they looked at, so that "problems: 0" can be trusted.
60. As a player, I want my saved game to go on after the update, so that I do not lose it.
61. As another user of HSL, I want an old project to fail with one clear message that names the script and the last old
    version, so that I can choose when to move.

## Implementation Decisions

### The language in one example

From the prototype of the guide, which Sonnet 5.6 at low effort can follow ("Trial of the new syntax"). The
[draft of the guide](trial/guide.md) shows every form.

```python
enum Phase: idle = 0, crisis = 1, peak = 2

vars country:
  honor: number
  rivals[]: country
vars global:
  arc_phase: Phase

judge(threshold, bonus = 0) -> count:
  count = 0
  for c in every_other_country():
    if c->is_rival_of(self) and has_stability < threshold:
      count += 1
      c.&honor -= 5
      self->add_political_power(bonus)

is_rival_of(viewer = PREV):
  self in viewer.rivals[]
```

### Objects

Source: [Scope model](issues/05-scope-model.md), changed by [Trial of the new syntax](issues/17-trial-of-the-new-syntax.md).

- `THIS` and `PREV` are errors in all sources, also inside strings. The one exception is `name = PREV` in a header.
- Object names are `self`, a loop variable, and a name given with `as` to any block that changes scope. The compiler works out
  the path of `THIS` and `PREV` that it writes.
- `ROOT` and `FROM` stay. A scripted effect or trigger that uses them lists them in its header, and the compiler checks every
  caller through all levels. A call from a place that does not have them is an error.
- `name = PREV` in a header names the caller's object. The call passes it as an argument. If another object is in that
  place at the call, the build fails; no hop is added.
- Inside a block whose object has a name, every effect, every call of an own effect or macro with effects, and every write says
  whose it is: `c->`, `self->`, `c.&x`, `self.&x`. Conditions there, and everything in a block without a name, act on the
  current object.
- An object name must not be bound again inside its block, and must not equal a variable of the definition, a word of the game
  or a tag. Blocks side by side may reuse it.
- Which blocks change scope, and to what kind of object, comes from the table. A block that no source describes is an error
  when an object name from outside is used inside it.
- A name used on the wrong kind of object is an error. An unknown kind is not checked.
- A name is either global or not. A read of a global without `global.` is an error, also for globals of the game.
- Object names work in the brackets of strings. `.yml` files are read and never changed.
- A payload sees `self`, and `ROOT` and `FROM` where the game sets them. The hops of the blocks on the way in are counted. A
  navigation line can take `as`.

### Variables

Source: [Variable rules](issues/06-variable-rules.md).

- Persistent variables and arrays are declared once per project, under `vars country:`, `vars state:` or `vars global:`, with a
  kind: `number`, `country`, `state`, `token` or an enum.
- Every write to a persistent variable has `&` and no read has it. Both a missing and a needless `&` are errors.
- Variables of the game and of a base mod are known from the index and not declared. A declaration of ours with the same name is
  an error.
- A temp belongs to one definition, macro or block that the game starts. The compiler gives it a name of its own in the output,
  also in strings. A temp array is emptied at the start of its definition.
- `vars chain:` declares a temp or temp array that a chain of effects shares. Its name is kept, it is not emptied, and a loop
  cannot use it as its variable. A temp of ours that a called definition of a base layer uses under the same name is an error
  that points at `vars chain:`.
- A scripted effect has parameters, with optional defaults, and results after `->`. The compiler writes the assignments around
  the call. Arguments are worked out before the hop of an arrow. Arrays are not passed. Scripted triggers have no parameters.
- An effect with parameters cannot call itself, also not through others.
- Errors: a temp read before it is set on every path; a value written and never read (`_` stands for a value that is not
  needed; `.yml`, interface files, strings and arguments count as reads); a loop variable assigned in its loop; a bare
  persistent variable as an argument after an arrow (`r->judge(honor)`).
- An assignment to a temp in a trigger is legal, but inside `OR:` or `NOT:` it is an error until a test in the console shows that
  it is safe.
- Enum words are written with their enum, and their numbers are written out in the declaration. A bare number, a bare word or
  a word of another enum is an error for such a variable.
- Kinds are checked in assignments, arguments, arithmetic, comparisons and `var:x`. `0` is legal for a country and means nobody.

### Project index

Source: [Project index](issues/07-project-index.md).

- `hsl.toml` at the root of a mod names the game folder and the base mods in order. The layers are the game, the base mods, the
  project. A file replaces the file with the same path in a lower layer; `replace_path` hides a folder.
- An `.include` takes its source from the topmost layer below the project that has the file.
- Sources of knowledge: the documentation of the installed game (names of triggers, effects and engine variables), a table made
  from the CWTools rules (kept here with its MIT notice), the corrections of HSL, and the scripts of all layers.
- Checked names: triggers, effects, scripted effects and triggers, events, focuses, decisions, missions, ideas, technologies,
  characters, ideologies, opinion and dynamic modifiers, tags and aliases, states, flags, event targets, and localisation keys
  by the English files. An argument whose kind the table does not know is not checked.
- A name with a macro parameter is checked after substitution. Of `flag@FROM` the part before `@` is checked. A name that the game
  builds while it runs is not checked.
- A definition of ours with the name of a definition in another file of a lower layer is an error, except where the game merges.
- The project layer also reads the `.txt`, `.yml` and interface files written by hand. Generated files and nested
  repositories are never read.
- Every run reads and checks the whole project. Only a `.txt` whose content changes is written. With any error nothing is
  written and nothing is removed. The incremental build by file time and its `--force` option go away.
- The index of the lower layers is cached in a folder of the user, never in the mod. An entry is out of date when the size or
  the date of its file changes.
- Without the game the build cannot run. `--without-game` runs the checks that need only the project, skips `.include` files, and
  lists what was not checked.
- When the game is newer than the version of the table, a build prints one line and goes on.

### Corrections

Source: [Engine quirks](issues/16-engine-quirks.md).

- One data file holds everything that HSL knows better than the table: structure words, blocks that change scope, arguments that
  take or refuse a variable, triggers that may relate an object to itself. The code has no rule about a single word of the game.
- Every entry has a proof and the version of the game. A proof is a line of a script of the game, a line of `error.log` that is
  the first error of its file, or a test in the console with its result.
- Known missing entries: `any_country_with_original_tag`, `all_country_with_original_tag` and `every_faction_member` change scope.
- A mod cannot add corrections, and no message mentions them.
- A separate command compares the table and the corrections with the installed game. It lists names that are new or gone, and
  corrections that the game contradicts or no longer needs.

### Comparisons and arguments

Source: [Comparisons](issues/08-comparisons.md), [Engine quirks](issues/16-engine-quirks.md),
[Marking deliberate exceptions](issues/11-marking-exceptions.md).

- `<`, `>`, `<=`, `>=`, `==` and `!=` work for variables and for triggers with a value. The compiler writes the trigger form, a
  `NOT` of the opposite, or `check_variable`. Arguments inside the block of a trigger are compared as arguments.
- `==` between a trigger and a number uses `check_variable` when the documentation lists the name as a variable too. Otherwise it
  is an error. A test in the console may relax this.
- Objects are compared with `==` and `!=`. The compiler writes `tag`, `state` or `check_variable`, with the variable on the left.
- An object related to itself is an error when both sides are provably the same, in comparisons and in every trigger and effect
  that relates two objects.
- Errors that show the right line: a yes/no trigger or a trigger with a name compared with something, a bare variable as a
  condition, a variable compared with `null`, `0 < x < 5`, `True` and `False`. Arithmetic beside a comparison stays an error.
- Two numbers that meet in a macro are compared by the compiler and the branch that cannot run is dropped. In ordinary code two
  numbers are an error.
- `name()` is `name = yes` and `name(no)` is `name = no`.
- An argument that wants an object takes the name of a variable. The compiler writes `var:x` where the game is known to take it, and
  otherwise enters the object and comes back. `var:` in an argument is an error; it stays for blocks (`var:rival as r:`).
- An argument that wants a number takes a variable only where a source shows it. Otherwise it is an error.
- `raw` leaves the language. New forms are a list with one element, a list over several lines, and the default of the game
  (`cost(x?50)`). Blocks without a name and `rgb` have no form and are written by hand as `.txt`.
- A line that does nothing is an error.
- `flags external:` declares a flag or an event target that the project reads and nobody sets, with a reason. A declared flag that
  something sets is legal; one that nobody reads is an error. Clearing a flag does not count as reading it.
- The message about a flag that nobody sets does not name this block. The entry of the error reference does, and says that the
  user decides.

### File structure

Source: [File structure rules](issues/09-file-structure-rules.md).

- The table says what the top level of a folder holds, what each block holds (triggers, effects or a list of fields), and how often
  a field may appear. A field is also known when scripts of a lower layer use it in the same kind of block. What the table
  does not cover is not checked.
- A folder that no lower layer has is an error.
- `elif` and `else` belong to the `if` or `elif` right before them. `else` after a loop is an error.
- A definition written twice in the project is an error that shows both places. Containers may repeat, and their contents are
  checked.
- A single field written twice is an error, also when an `.include` adds the second one with `+x:`. Repeats that vanilla itself
  has are not reported.
- An address must name one block. A number carries the count, `else_if[5 of 6]`; numbers start at 0 and count the file of the lower
  layer before any change. An attribute that fits several blocks is an error.
- The case of an `.include` name must match its source. A `.yml` file without a BOM is an error.

### Macros

Source: [Checks through macros](issues/15-checks-through-macros.md).

- The compiler works out from the body what each parameter expects. The body is checked once, also when nobody calls the macro, and
  each call is checked after substitution. The results are kept per macro, arguments, kind of object and place.
- An error in the body points at the body and is printed once. An error of a call points at the call, with a `macro:` line for each
  macro on the way. When all calls fail in one line of the body and at least two calls differ, the body is at fault.
- A macro in a place that does not take its contents is one error.
- A parameter is always written `_x_`. In strings and built names only `{_x_}` is replaced.
- A macro that writes to a variable of the caller gets it as `&x` when it is persistent, and as `x` when it is a temp. The body
  writes the parameter without `&`.
- An argument may be passed by name after the ones passed by position. Unused, repeated, missing and extra ones are errors, and so
  is a default that names another parameter.
- `defined(...)` takes a parameter of the same macro and stands alone. A parameter with the default `null` is an error outside it. An
  argument that was not given counts as not given in inner macros too.
- A branch that is dropped at a call is checked with the body only. A macro that nobody calls is legal. The order of files and macros
  does not matter. A macro that calls itself is an error that shows the chain.
- Macros that work as a group share temps through `vars chain:`.
- `GER->$m(FRA)` works in conditions as it does in statements.
- `$compare`, `$has_stability`, `$date`, `$clamp_temp_variable` and the four `has_*_flag_days` macros leave the standard library.

### Errors and output

Source: [Error messages](issues/10-error-messages.md). The form comes from [the prototype](prototype/error-messages.md):

```
common/national_focus/soviet.include:2938:70: error[missing-colon]: `if` needs `:` at the end of the line
      if not has_completed_focus(SOV_the_rightful_heir_to_the_empire)
                                                                     ^
  write: if not has_completed_focus(SOV_the_rightful_heir_to_the_empire):
```

- The first line makes sense alone and points at the line of our source that has to change. The other place gets a line of its own,
  `lands in:` or `macro:`.
- `write:` stands only when exactly one correction is right. Otherwise `similar:` (up to three names), `names here:` or a list of
  blocks follows. `why:` stands where the rule is not obvious. No name of the parser appears.
- A run collects all errors and prints 20 in full, syntax errors first, then by path and line. The same mistake with the same name
  is printed once with `also at:`. The rest is counted by code. `--all` prints everything.
- A syntax error hides the other checks of its top-level definition only. The name of the definition still counts as known.
- The last line is `failed: ...`, `ok: ...`, or `partial: ...` for a build without the game. `--verbose` lists all files. Everything goes
  to stdout, with paths from the root of the mod and `/`.
- A failed build prints one line that names `--explain`, just before the verdict.
- Exit codes: 0 is clean, 1 is errors in the sources, 2 is a build that could not run, including a failure of the compiler
  itself.

### Error codes

Every code has an entry in the error reference. The last column shows the cases of the catalogue that must fail with it.

| Code                  | Mistake                                                                                   | Cases      |
|-----------------------|-------------------------------------------------------------------------------------------|------------|
| `missing-colon`       | a header without `:`                                                                      |            |
| `syntax`              | anything else that cannot be read, with the right form where it is known                  |            |
| `python-word`         | `True`, `False`, `None`, `return`, `len()`                                                |            |
| `raw-in-source`       | `raw`                                                                                     |            |
| `dead-line`           | a line that does nothing                                                                  |            |
| `this-in-source`      | `THIS`                                                                                    | s2         |
| `prev-in-source`      | `PREV` outside a header                                                                   | s3, s3, s7 |
| `missing-header`      | `ROOT` or `FROM` used and not in the header                                               | s8         |
| `caller-object`       | a caller has no such `ROOT` or `FROM`, or another object than the one it passes           |            |
| `missing-owner`       | an effect or a write in a named block without an object                                   |            |
| `ambiguous-owner`     | a bare persistent variable as an argument after an arrow                                  |            |
| `name-taken`          | an object name bound again, or equal to a variable, a word of the game or a tag           |            |
| `unknown-hop`         | an outer name used inside a block that no source describes                                |            |
| `wrong-kind`          | a value or an object of another kind than wanted                                          |            |
| `same-object`         | an object related to itself                                                               |            |
| `unknown-name`        | a name that nothing defines, declares or sets                                             | n1, n2, v2 |
| `missing-global`      | a global without `global.`                                                                | s5, s6     |
| `missing-ampersand`   | a write to a persistent variable without `&`                                              | v1         |
| `needless-ampersand`  | `&` on a read or on a temp                                                                |            |
| `unset-temp`          | a temp read where it may not be set                                                       |            |
| `unread-value`        | a value written and never read                                                            |            |
| `bare-word`           | a word or a number where a word of an enum is wanted, or a word that nobody declared      | v4         |
| `loop-variable`       | a loop variable assigned in its loop                                                      |            |
| `temp-in-group`       | a temp assigned inside `OR:` or `NOT:` of a trigger                                       |            |
| `shared-temp`         | a private temp that a called definition of a lower layer also uses                        |            |
| `recursive-call`      | an effect with parameters or a macro that calls itself                                    |            |
| `argument-count`      | a missing, extra or repeated argument                                                     |            |
| `trigger-parameters`  | a scripted trigger with parameters                                                        | r2         |
| `trigger-compared`    | a yes/no trigger or a trigger with a name compared, or a variable used as one             |            |
| `null-comparison`     | a variable compared with `null`                                                           |            |
| `chained-comparison`  | `0 < x < 5`                                                                               |            |
| `constant-comparison` | two numbers compared in ordinary code                                                     |            |
| `math-in-comparison`  | arithmetic beside a comparison                                                            | r1         |
| `var-in-argument`     | `var:` in an argument                                                                     |            |
| `needs-number`        | a variable where the game takes only a written number                                     |            |
| `wrong-folder`        | a definition that the folder does not hold, or a folder that nobody knows                 | f1         |
| `wrong-block`         | a trigger, an effect or a field that the block does not hold                              | f4, f5     |
| `else-without-if`     | `elif` or `else` without its `if`                                                         | f3         |
| `duplicate-name`      | a definition written twice, or one that a lower layer has                                 | f6         |
| `repeated-field`      | a single field written twice                                                              |            |
| `address-unknown`     | an address that fits no block, or an `.include` without a source                          |            |
| `address-ambiguous`   | an address that fits several blocks                                                       |            |
| `address-count`       | another number of blocks than written                                                     |            |
| `file-name`           | the case of an `.include` name differs from its source                                    |            |
| `missing-bom`         | a `.yml` file without a BOM                                                               |            |
| `unset-flag`          | a flag or an event target that nobody sets                                                |            |
| `unused-declaration`  | an external flag that nobody reads                                                        |            |
| `macro-place`         | a macro in a place that does not take its contents                                        |            |
| `macro-parameter`     | a parameter not written `_x_`, not used, repeated, contradictory, or with a bad default   |            |
| `missing-braces`      | a parameter without braces in a string, or an unknown name in braces                      |            |
| `misplaced-defined`   | `defined` with other conditions or on a foreign name, or an optional parameter outside it |            |
| `config`              | a missing or wrong `hsl.toml`, exit code 2                                                |            |
| `no-game`             | the game or a base mod is not found, exit code 2                                          |            |
| `internal`            | a failure of the compiler, exit code 2                                                    |            |

Five cases become legal, because the new language gives them the meaning that the author wanted or makes the mistake impossible.
They pass when the compiled script is right:

- a1: the variable in the argument is written in a form that the game takes.
- c1: `has_stability < 0.25` is written as a trigger.
- s1: the loop variable is still the country of the loop after the hop.
- s4: `FROM == self` is a test of the tag. The source as it stands fails with `this-in-source`.
- v3: the two loops use different temps.

A case may hold a second old form. Its test then uses a source where the mistake of the case is the only one.

### Guide, reference and questions

Source: [Reference for agents](issues/13-reference-for-agents.md).

- `guide.md`, at most 300 lines, starts from the draft of the trial. `--guide` prints it. It holds only what an agent cannot guess from
  Python and does not learn from an error, and ends with the traps that the compiler does not see.
- `errors.md` has one entry per code: a wrong example, the right one and the reason. `--explain` prints an entry.
- `--find` takes one or more names and answers from the index: what a name is, on which object it works, its arguments in the form of
  HSL, where it is defined. It covers own effects with parameters and results, macros, variables, fields and ids. An unknown
  name lists similar ones and still ends with exit code 0. It works while the sources have errors and writes nothing.
- `ReadMe.md` stays for people and links to the guide instead of describing the language. The Notepad++ language file gets the new
  words.
- The shared rule of the mods about compiling gets the new command and one sentence: read `--guide` before the first change.

### Structure of the compiler

- Today one pass turns the parse tree directly into output, without positions, one file at a time. The new compiler has four stages
  over the whole project: read all sources into trees that keep positions, bind names, check, write. The checks know nothing
  about the text of the output, and the writer relies on names that are already bound.
- Positions survive line continuations, macros and payloads.
- All stages report to one collector of errors, which orders, merges and prints them.
- The index of a layer is built in several processes and is the only thing that is cached.
- The compiler command, the watcher and the profiler use the same entry point.

### Moving the mods

Source: [Migration of the mods](issues/12-migration-of-the-mods.md).

- The version is 0.2.0. There are no editions and no mode for old code. A project without `hsl.toml` gets `error[config]`, which
  says that it was written for HSL 0.1 and names the script and the last old version, `v0.1/v0.1.5`.
- The work happens on the branch `next` in a git worktree beside this repo, `hsl-next`. The folder `hsl` stays on `develop`, and the mods
  build with it until the switch. The first change on `next` is the error about a missing `hsl.toml`, so that the new compiler run on a
  mod by mistake writes nothing.
- The general part of the script is published with HSL. The part about our mods, with its file of decisions (words of enums,
  reasons of external flags, chosen names), lives in the shared core. It always starts from the current sources.
- The comparison tool reads the old and the new output as trees and allows five differences: other names of temps, one to one in a
  definition; assignments of parameters and results; an emptied temp array; a comparison of two numbers that is gone; merged
  blocks. Anything else fails.
- The script reports a temp array that a definition reads and does not fill, because emptying it would change its meaning. It belongs
  into `vars chain:`.
- Mistakes that the compiler finds in the mods are fixed before the switch, in the old source, by normal commits.
- Two single fields in one block are converted so that the game does what it does today, after a test in the console.
- At the switch the generators of the core, the checks of the mods, the shared rule and the sources change together. Checks that the
  compiler replaces and old scripts that made one edit are deleted.

### Order of the work

A step is done when its tests pass and copies of both mods have gone through the script and build without an error.

1. Tests in the console, the comparison tool, the reference output.
2. `hsl.toml`, the index, contents of folders and blocks, error messages. The old forms still work.
3. Objects.
4. Variables, parameters and results, enums, external flags.
5. Comparisons, variables in arguments, `raw`, lines that do nothing.
6. Macros, addresses and repeated blocks in `.include`.
7. Guide, `--find`, `--explain`, the second run of the trial.
8. The switch, right after a release of the mods.

When a step finds a deliberate case that has no form, the work on that rule stops and the user decides.

Step 8 may start when there is a decision for every mistake that nothing reported in the trial, and in each of its 12 tasks at least 4
of 5 runs reach the right code in at most 3 builds. A task that fails is run again after a change of the guide, a message or a form.

### Tests in the console

They come first, because rules depend on them. Parameters stand on the first one: if it fails, that part of the language is decided
again.

1. A temp survives a hop and a call, in both directions.
2. Which of two `ai_will_do`, and which of two `completion_reward`, in one focus the game reads.
3. What `PREV` means inside `PREV:`.
4. Whether `=` of a trigger with a number means "equal" or "at least".
5. What an assignment to a temp does inside `OR:` and `NOT:` of a trigger.
6. Whether math with `clamp` works in `common/on_actions` in a file without other errors.

### Chosen while writing this specification, not discussed

- `$GER` for a tag is an error that shows `GER`. The mods write both forms today, `$GER` in about 6,100 lines of `_sandbox` and 9,400 of
  `_sandbox-r56`. The guide of the trial knows only `GER`, and the judging of the trial counted `$GER` as a mistake. The script
  converts it and the output stays the same.
- `&` on a read is an error. About 60 loops and conditions of `_sandbox` have it. The script removes it.
- `true` and `false` in small letters are errors like `True` and `False`. The mods do not use them.
- `--force` is refused as an unknown option, because every run is a full one.
- A build of a mod should take no longer than a full build today: 16 s for `_sandbox`, 24 s for `_sandbox-r56`.
- The names of the error codes that no ticket or sample mentions.

## Testing Decisions

A good test gives the compiler a project and looks at what a user would see: the exit code, the printed text and the written
files. It does not call inner functions and does not look at trees, so the inside can be rebuilt without touching the tests.
There are two seams, confirmed by the user.

**1. The command of the compiler.** A test puts a small project and a small made-up game into a temporary folder and runs the command.
The made-up game (some documentation, scripts, localisation and a base mod) is part of the tests, so no test needs an
installed game. Through this seam go:

- every case of the catalogue: it fails with the code of the table above, or the compiled script is right;
- every example of the guide, compared with the expected result;
- every entry of the error reference: the wrong example gives exactly its code, the right one builds, and no code lacks an entry;
- the silent mistakes listed in "Checks through macros", `slots[political_advisor]`, and `honor + 1`;
- error output: position after line continuations, in a payload and in a macro; merging of equal errors; the limit of 20; the
  verdict; exit codes;
- all or nothing: with one wrong file no `.txt` changes; without changes nothing is written;
- layers: a replaced file, `replace_path`, a file of the base mod as the source of an `.include`, a stale cache;
- `--find`, `--explain`, `--guide`, `--all`, `--verbose`, `--without-game`;
- the data of HSL: a correction without a proof or a version is rejected.

**2. The commands of the move.** The script takes a folder of old sources and gives a folder of new ones; the test builds both and compares.
The comparison tool gets two folders. For each of the five allowed differences there is a pair that must pass, and for each a
pair that is almost the same and must fail, because a tool that lets too much through would hide a broken mod.

**By hand, at the end of each step**: the script and the build on copies of both mods, with the real game, and the comparison with the
reference output. After the switch one observer run of each mod must show no new line in `error.log`.

Prior art: the golden test of the demo, the helper of the regression tests that compiles one source in a temporary folder, the tests of
payloads and removals, and the check of the catalogue, which already builds a mod and a game in a temporary folder. The few old tests
that call inner functions move to the first seam. `demo.hsl` stays as a test only and is rewritten in the new language.

A bug of a mod that the language caused becomes a new case of the catalogue together with its fix.

## Out of Scope

- Checks in the running game, such as reading `error.log` and observer runs, beyond the ones named above.
- Design checks of the mods (arcs, Honor, rivals) and a plugin mechanism for them.
- A full type system. Kinds go no further than described here.
- Checks of vanilla text and of the source of a base mod.
- A mark or an option that switches a check off.
- A JSON form of the output, and a skill for agents.
- A comparison of the old and the new language with an LLM.
- Repair of the mistakes already found in the mods. They are listed below and belong to the trackers of the mods.

## Further Notes

- The tickets of the implementation go into `issues/` of this folder. The numbers up to 17 belong to the map, so they start at 18.
- This specification and its tickets change only on `next`, in the folder `hsl-next`. The copy on `develop` stays old until the merge.
- The worktree uses the Python of `hsl/venv`.
- Research reports stay on the local branches `research/<name>`. The CWTools rules are for game version 1.19.3, the installed game
  is 1.20.2.1.
- Not proven, and the reason for the tests in the console: everything the catalogue says about the behaviour of the game comes from
  tickets of the mods and from reading scripts.
- The trial had five runs per task. A mistake that happens once in twenty tries can have been missed. The limits of 300 lines, 20
  errors and "4 of 5 runs, 3 builds" are guesses.
- "A value written and never read is an error" made one of 25 answers add a log line only to satisfy it. Look at this rule again in the
  second run of the trial.
- Found in the mods and not fixed:
  - `mate != sandbox_side_mate_a` in the shared scripted effects compares with `THIS`, so a leader of a faction may fill both slots
    of allies. Not tested in the game.
  - 134 focuses of `_sandbox-r56` have two `ai_will_do`.
  - Comments of the macros `$add_honor` and `$add_tyranny`, of the scenarios, and the GDD pages "Rivals System" and "Scenarios" blame
    the form of the math for errors that came from a wrong line above it.
