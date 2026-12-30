# 06 - Variable rules

Label: wayfinder:grilling
Type: grilling
Status: resolved
Blocked by: 01

## Question

How does HSL tell a deliberate variable from a typo, and a persistent variable from a temp one? Decide:

- whether variables and arrays are declared, where, and for which lifetimes and scopes;
- what happens when one name is used both with and without `&`;
- whether a read before any write is an error;
- how a temp variable is protected from an effect called inside its loop;
- whether enum-like values are declared and compiled to numbers (mod ticket 27);
- whether a variable that holds a country or a state declares its kind, so that `var:x as r:` can be checked ("Scope
  model", point 7).

Settled by "Scope model": a name is either global or not, and reading a global without `global.` is an error.

## Answer

Settled with the user on 2026-12-30 in two rounds. A persistent variable is declared once, a temp belongs to one
definition, and effects exchange values through parameters and results.

```python
enum Phase: idle = 0, seeded = 1, live = 2, peak = 3

vars country:
  honor: number
  rivals[]: country
vars global:
  sandbox_scenario_phase: Phase
vars chain:
  sandbox_cw_new_sides[]: country

# Today                                       # New HSL
judge_side():                                 judge_side(side_overlord, was_overlord = 0) -> new_overlord:
  new_overlord = 0                              new_overlord = 0
  if side_overlord != was_overlord:             if side_overlord != was_overlord:
    new_overlord = 1                              new_overlord = 1

side_overlord = own_overlord                  new_overlord = judge_side(own_overlord)
was_overlord = 0
judge_side()
```

1. **Persistent variables and arrays are declared**, once per project, in any `.hsl` file, under their owner: `country`,
   `state` or `global`. A write with `&` to an undeclared name, and a read of a
   name that nothing declares or sets, are errors that list similar names. Inferring the names from the
   assignments was rejected: a typo in a write (`&honr += 1`) would create a new variable. Closes case v2.
2. **`&` stays, on every write.** `total = 0` for a declared `total` and `&total = 0` for an undeclared one are errors, so
   nobody overwrites a persistent variable that they did not know about. A read needs no `&`, because one name cannot be
   both persistent and temp. Closes case v1.
3. **A temp is private to its definition**, or to the block that the game starts. It is not declared. The compiler gives
   it a name of its own in the `.txt`, also in strings such as `[?i]`. Reporting collisions was rejected, because this
   makes them impossible. The price is longer names in the `.txt` and in the console. Closes case v3.
   A temp array is emptied at the start of its definition ("Trial of the new syntax").
4. **Scripted effects have parameters and results.** The compiler writes the arguments to temps before the call and takes
   the results after it. A missing or extra argument is an error. A parameter may have a default. A result that is not
   needed is written `_`. Scripted triggers get no parameters: a temp set inside an `OR` could change the result. This
   widens point 5 of "Scope model" and makes case r2 legal for effects.
5. **Reading a temp before it is set is an error**, also when only one branch or a loop body sets it. The game would read
   0. A zero is written out: `x = 0` or a default `keeps_window = 0`. A persistent variable is 0 until its first write,
   so the check does not cover it.
6. **Enums.** A word is always written with its enum: `Phase.peak`. The numbers are written out, because a new order of
   words would break saved games. A bare number, or a word of another enum, is an error for such a variable. A bare word
   that nobody declared is an error as well. Closes case v4.
7. **Kinds**: `number`, `country`, `state`, `token` and the enums. A persistent variable and a parameter take their kind
   from the declaration or the calls, a temp from its assignments. Errors: `var:x` on a number, arithmetic on a country,
   a country compared with a state or with a number other than 0, a write of another kind, and a variable of a country
   read on a state. `0` stays legal for a country and means "nobody". An unknown kind is not checked. Types go no
   further than this.
8. **A variable that is written and never read is an error**, persistent or temp. `.yml` files, the interface, strings and
   arguments count as reads. An index or a result that is not needed is written `_`. In a macro the check runs on its
   body, not on each expansion.
9. **Arguments across an arrow.** `r->judge(honor)` is an error when `honor` is a persistent variable, because the
   game would read the `honor` of `r` and a Python reader expects the caller's. Write `self.honor` or `r.honor`. This holds
   for the triggers and effects of the game too. Temps and globals pass as they are. Arguments of our own effects are
   worked out before the hop.
10. **`vars chain:`** declares a temp that a whole chain of effects shares on purpose, for a value read many calls deeper
    or for an effect of the base game that wants a temp. Its name is not changed, and it reads 0 or empty when nobody set
    it. A loop cannot use it as its variable. If a called definition of the base game uses a temp with the name of one
    of our private temps, that is an error that points at `vars chain:`.
11. **Macros** follow the same rule: their temps are their own and everything else comes as an argument, for example
    `$sandbox_log_honor(expired, _other_ = v, _old_ = honor, _new_ = honor)`. A macro gives a result back through a
    parameter that received a name, as `$sandbox_randi(roll, ...)` does now. Details in "Checks through macros".
12. **Small rules.** An effect with parameters cannot call itself, not even through others. A loop variable cannot be
    assigned inside its loop. Variables of the game and of the base mod are not declared: the project index knows them,
    and a declaration of ours with the same name is an error. Arrays are not passed as parameters; they are persistent or
    `vars chain:`.

Facts behind the decisions, from the compiled `.hsl` files (`_sandbox`, and `_sandbox-r56` where it is given):

- 127 persistent variables and 88 persistent arrays, 40 of them global; 282 temps and 20 temp arrays. One name is both
  persistent and temp, `sandbox_was_overlord`.
- 65 of 1050 definitions read a temp that they did not set (69 of 1500), 19 give a result back that way. The base game
  passes temps to its scripted effects in 51 places.
- 91 temp names are written in more than one definition.
- No `.yml` file and no `.include` payload reads a temp of ours, so the compiler can rename them. We call 30 definitions of
  the base game (26), and none of them shares a temp with us.
- Compared with a bare number: `sandbox_scenario` 359 times, `sandbox_target_variant` 299, `sandbox_scenario_phase` 154.
- Three variables that we read come from the base game and not from us: `SOV_great_purge_counter`, `HRE_states`,
  `is_balkan_nation`. About fifteen more are variables of the engine, such as `num_of_factories`.
- Two temp arrays cross definitions and need `vars chain:`: `sandbox_cw_new_sides`, and `eligible`, which 17 or more
  effects of the arcs fill for their caller.
- About 20 macros read a temp of their caller, most of them for the log. No definition calls itself.
- Rule 8 finds no forgotten variable today. It does find loop variables and indexes that nobody reads (up to 57 in the
  compiled files, some of them added by the compiler); those become `_`.

Not tested in the game: that a temp survives a hop and a call in both directions. Live code and the base game rely on
it, but note 7 of mod ticket SM 05 says otherwise. Parameters stand on this, so test it in the console before the
implementation.
