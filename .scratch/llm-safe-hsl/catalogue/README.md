# Catalogue of real mistakes

The acceptance list of the specification "LLM-safe HSL": the new HSL must reject every case in `cases/`, or make it
impossible to write. Collected on 2026-12-30 from the tickets, the git history and the `check_*.py` scripts of
`_sandbox`, `_sandbox-r56` and their shared core, and from the `fix:` commits of this repo.

Run the cases against the compiler:

    venv/Scripts/python .scratch/llm-safe-hsl/catalogue/check.py --show

Today 22 of 24 are accepted. `--show` prints the compiled script, or the error. A rejection counts only when the error
is about the mistake of the case and not about something else.

How to read the tables:

- "SER NN" is `_sandbox/.scratch/scenario-engine-regressions/issues/NN-*.md`, "SM NN" the same under
  `salient-mechanics/`. "core", "r56" and "hsl" mark commits of the shared core, `_sandbox-r56` and this repo; an
  unmarked commit is of `_sandbox`.
- "Places" are taken from the ticket or the commit. The same shared code exists in both mods and is counted once.
- What the game does comes from the tickets. Nothing was run in the game for this catalogue.

## What it says

1. **Scope mistakes dominate.** They are about ten separate incidents out of about twenty-five, one of them in 382
   places. In every one the script is valid for the game and the feature is silently dead or wrong. Only case s1 is a
   compiler bug. In the others the author wrote the wrong keyword or the wrong number of steps.
2. **Next come the `global.` prefix, words used as values, and forms the game does not accept.**
3. **Typos and a forgotten `&` are rare on record.** One small incident each; no unknown variable was found at all. This
   is probably an undercount: a wrong name shows in `error.log` and gets fixed before anybody writes a ticket, while a
   wrong scope is legal script and shows nowhere. So the catalogue measures which mistakes survive, not how often each
   one is made.

## Scope

| Case                            | Mistake                                                                     | In the game                                                      | Source                                      | Places                |
|---------------------------------|-----------------------------------------------------------------------------|------------------------------------------------------------------|---------------------------------------------|-----------------------|
| s1-loop-variable-after-hop      | a loop variable read after a scope change that is not a loop becomes `THIS` | the country is compared with itself                              | SER 63, 61                                  | 2 loops               |
| s2-this-after-hop               | raw `THIS` after a hop means the target of the hop                          | the country is compared with itself                              | SER 61; SM 08 note 2; core eb0aafc; b80cde1 | about 14              |
| s3-extra-prev-hop               | one `PREV:` too many                                                        | the list goes to the wrong country, the reader sees an empty one | SER 09, d20bc0e                             | 1                     |
| s3-wrong-number-of-hops         | `PREV` inside `any_owned_state` is the owner                                | always true: +2 rivalry a month for every pair                   | `telemetry-and-rivals/03`, 7c7032c          | 1                     |
| s4-scope-compared-as-variable   | `FROM == THIS` becomes `check_variable`                                     | never true                                                       | r56 `playtest-audit/03`; SM 05 note 5       | 4                     |
| s5-global-prefix-missing        | a global read without `global.`                                             | reads 0, arcs never ignite                                       | SER 04, da69762, core 68c47db               | 20                    |
| s6-game-variable-without-global | `threat` for `global.threat`                                                | reads 0                                                          | 74f9397                                     | 1                     |
| s7-prev-without-a-hop           | `PREV` before any scope change                                              | the country itself                                               | SER 77                                      | 382 focuses           |
| s8-root-depends-on-the-caller   | an effect reads `ROOT`, one caller has another `ROOT`                       | writes to nothing or tests the wrong country                     | core cf10065; r56 cee4b04                   | 11 lines, some macros |

`rivals[0] == PREV` is legitimate: a variable on the left, a scope on the right, about 330 uses in each mod. Only a scope
keyword on the left is case s4.

## Variables

| Case                     | Mistake                                              | In the game                                 | Source                                  | Places                            |
|--------------------------|------------------------------------------------------|---------------------------------------------|-----------------------------------------|-----------------------------------|
| v1-persistent-then-temp  | one name with and without `&`                        | two variables, the reader sees an empty one | c55ac91                                 | 2                                 |
| v2-unknown-variable      | a name nobody assigns                                | reads 0                                     | none, probe only                        | 0                                 |
| v3-loop-temp-overwritten | a called effect uses the loop variable of its caller | the loop goes on from a wrong index         | SER 104, 82aab67, `check_loop_temps.py` | 1                                 |
| v4-word-as-value         | a word stored in a variable                          | all words are equal                         | SER 27, 28, 89                          | 157 lines in r56, then 114 and 98 |

## Comparisons and arguments

| Case                                | Mistake                                                                       | In the game                                      | Source                                               | Places                                |
|-------------------------------------|-------------------------------------------------------------------------------|--------------------------------------------------|------------------------------------------------------|---------------------------------------|
| c1-trigger-compared-as-variable     | `has_stability < 0.25` becomes `check_variable`                               | not known, see below                             | `docs/gdd/Tyranny System.md`, SER 92                 | worked around by `$compare` and `raw` |
| a1-argument-form-the-game-rejects   | a temp name, `var:` or an array element where the game wants a tag or a scope | fails silently, or the game drops the whole file | `economic-posture/verification-run.md`; SM 05 note 6 | 5                                     |

The sources contain 216 `raw` lines. Not all of them are workarounds for c1.

## File structure

| Case                           | Mistake                                           | In the game                         | Source                              | Places     |
|--------------------------------|---------------------------------------------------|-------------------------------------|-------------------------------------|------------|
| f1-effect-in-on-actions-folder | an effect defined in `common/on_actions/`         | does not exist                      | SER 01                              | 4 hooks    |
| f3-else-without-if             | an `else` whose `if` is gone                      | dropped, no arc is ever picked      | b0714b4, SER 29, `check_if_else.py` | 2          |
| f4-splice-outside-its-block    | a `+` line at the wrong indent in an `.include`   | the payload lands outside the focus | SER 17, `check_focus_splices.py`    | 63 focuses |
| f5-effect-inside-a-trigger     | an effect inside a trigger                        | ignored or an error                 | SM 08 note 1                        | 1          |
| f6-duplicate-event-id          | two events with one id                            | the wrong event fires               | bb814d8                             | 1          |

The compiler also accepts one top-level name defined twice in a file. No incident is on record, f6 stands for both.

## Names

| Case                         | Mistake                                             | In the game                             | Source                                     | Places    |
|------------------------------|-----------------------------------------------------|-----------------------------------------|--------------------------------------------|-----------|
| n1-unknown-trigger-or-effect | `clear_country_flag` for `clr_country_flag`         | an error in `error.log`, the flag stays | r56 61d5cf4, fixed the same day in 9a50ade | 5 or more |
| n2-unknown-id                | an id that exists in Rt56 only, used in shared code | an error in `error.log`                 | SER 03                                     | 5 ids     |

## Legal in the new HSL

"Comparisons" gives c1 and s4 the meaning that the author wanted, so the new compiler accepts them. They are solved when
the compiled script is right: `has_stability < 0.25` as a trigger, and `FROM == self` as a `tag` test.

## Already rejected

They stay in the list, so that the new HSL does not lose them.

| Case                         | Mistake                                                   | Source                                                            |
|------------------------------|-----------------------------------------------------------|-------------------------------------------------------------------|
| r1-math-left-of-a-comparison | `if now - stamp >= 6`                                     | hsl 8c455b1, `economic-posture/verification-run.md`, core cf10065 |
| r2-effect-with-parameters    | an effect defined with parameters, which only macros have | SM 03 note 4                                                      |

"Variable rules" gives scripted effects parameters, so r2 stops being a mistake there. For a scripted trigger it stays an
error, and the case must then be tested on a trigger.

The message for r2 is `Unexpected token Token('COLON', ':')`. It names neither the mistake nor the way out.

## Compiler bugs already fixed

Correct source compiled wrongly, so they are regression tests of the compiler and not cases: hsl 8c455b1 (`x != $TAG`
lost its negation, tuples leaked, a stray `else` after `if defined`, `break` in `match`, a negative `range` step), 145f64a,
711d3a1, c2f41ce.

## Left out

- **Design mistakes.** The code does what it says and the design was wrong: for example SER 82 and 76 (a country counts
  as its own ally or target), 78 (state ids of Rt56), most of SER 53-118, `opinion-scale` and `civil-war-cap`. They need
  knowledge of the mod and stay in its `check_*.py`.
- **Quirks without a case.** Slot 0 of an empty array prints the country's own tag in localisation (66ad230, f153ebf);
  the case of an `.include` file name must match vanilla (90b343b).

## Not certain

- **f5.** SM 08 blames `set_temp_variable` inside a trigger. The documentation of the game lists it both as a trigger and as
  an effect, so that explanation is doubtful. The case uses `add_stability`, which is an effect only.
- **Temps across a hop.** SM 05 note 7 says that a temp written inside a scope hop does not travel out. SER 104 shows a
  temp shared between effects, and live code relies on it (`99_sandbox_scripted_effects.hsl:1316` writes `probe_overlord`
  inside `OVERLORD:` and reads it after). The note is probably wrong. Not tested, so it is no case.
- **c1.** No feature is known to have died of it, only the workarounds are on record. The game documents
  `has_stability` and 87 more triggers as variables too, so the comparison may work for them. It cannot for triggers
  without such a variable (`communism > 0.3`, `air_base < 10`).
- **f2 and f7, removed.** SER 02 blamed a math block with `clamp` in `common/on_actions/`, c3a8905 one that starts from
  `arr^num`. Both logs have a wrong line above the math in the same file, and after such a line the game reads every math
  block of the file as 0. So the causes are f1 and n1, and one wrong name costs all the math below it. The form of f2 is not
  tested alone; see "Engine quirks".
- **c2, removed.** The list had a case for `$add_tyranny(15)`, a number where a macro compares a variable, after SM 04
  note 3. The note is wrong: `game.log` shows that `$add_tyranny(-5, tyranny_election)` changes the value.

## Sources of today

A parse of all `.hsl` files of both mods (82 and 83) looked for live cases of s1, s2 and v1:

- s1: none left.
- s2: one, `common/scripted_triggers/99_sandbox_war_targets.hsl:3014`. It copies the vanilla focus `PER_hormuz_crisis`
  exactly, so the quirk is Paradox's.
- v1: one name, `sandbox_was_overlord` in `common/scripted_effects/99_sandbox_scripted_effects.hsl`: persistent at 1318 and
  1390, temp at 628, 659 and 666. If the temp is still alive at 1390 it hides the
  persistent one. A possible collision, not a proven bug.
