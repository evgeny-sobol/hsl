# 12 - Migration of the mods

Label: wayfinder:grilling
Type: grilling
Status: resolved
Blocked by: 05, 06, 07, 08, 09, 11, 15, 16, 17

## Question

In what order do the changes arrive, and how do `sandbox-mod-core`, `_sandbox` and `_sandbox-r56` move to them? Decide
the steps, what a script converts and what needs a human, how to prove that the compiled `.txt` did not change where it
should not, how outside users of HSL are told, and whether there is a language version or edition.

From "Scope model": a script can replace `THIS` and `PREV` where they point inside their own definition (about 2600 uses, macros expanded, in
`_sandbox`). The 19 definitions that read the caller's object (21 in `_sandbox-r56`) get a header, and
`can_PREV_get_wargoal_on_THIS` alone has about 1470 calls. The compiled output must stay the same.

From "Variable rules": a script can write the 215 or so declarations with their owner and most kinds, the parameters of
the 65 definitions (69 in `_sandbox-r56`) and of about 20 macros, and replace the bare numbers of the arc variables with
enum words. The arc builder in the core generates code and must change with them. A human names the enum words. Here the
`.txt` does change: temps get new names and calls get extra assignments, so "the output stays the same" needs another
proof than for the scopes. Numbers of enums must stay as they are in saved games.

From "Project index": both mods get an `hsl.toml` and the new command `compiler.py <mod>`; the rule `compile-after-hsl.md`
in the core and the README of this repo change with it. `tools/compile_hand_copy.py` of the core and
`romania_ttbe.include.vanilla` go away.

From "Comparisons": a script can replace `$compare`, `$has_stability`, `$date`, `raw` comparisons and `X->tag(Y)` by operators.
The compiled output stays the same, except that comparisons of two numbers disappear.

From "File structure rules": a script can turn `+x:` into `x:` where the block already has an `x`, and write the number and the
count of every address that fits several blocks. The `.txt` changes: 351 and 428 `completion_reward` and 134
`ai_will_do` blocks merge into the first one. Test in the console first which of two blocks the game reads, because a
merged `ai_will_do` may change what the AI picks. `check_if_else.py` and rule 1 of `check_focus_splices.py` go away.

From "Reference for agents": the rule `compile-after-hsl.md` of the shared core gets the new command and the sentence about
`--guide`. It has to change together with the sources, or agents write the old form.

From "Whether to measure with an LLM": the 12 tasks of "Trial of the new syntax" run once more with the finished compiler
before the mods are migrated. Give this step its place in the order.

From "Checks through macros": a script can rename the 13 parameters that are not written `_x_`, put braces around the 15 that
stand bare in a string, add `&` to arguments that a macro writes to, and replace `$clamp_temp_variable` and the
`has_*_flag_days` macros. The groups of macros that share temps get a `vars chain:`. The `.txt` changes only where temps get
other names.

From "Engine quirks": a script can drop `var:` in arguments. The `.txt` stays the same where the game takes `var:`. The detours
through `var:x:` and `PREV:` by hand, and the math that was split because of f2 and f7, still work and can stay. Correct the
comments and the GDD pages that blame the form of the math.

From "Marking deliberate exceptions": a script can turn every `raw` into the HSL form; the `.txt` stays the same. A human writes the
reasons of the four external flags. The first build shows which entries the list of corrections misses. If it finds a
deliberate case that is not a flag, the user decides, because HSL has no mark. Decide when this first build runs: early
enough to change the design.

From "Trial of the new syntax": a script can put the name in front of effects and writes inside named blocks, about 250 places in
`_sandbox`; the `.txt` stays the same. A temp array gets one more line at the start of its definition.

## Answer

Settled with the user on 2026-12-30 in one round. The core and both mods move to the new HSL once, in one session, with a
script. Until that day they live on the old compiler, and every step of the work is tried on copies of them.

1. **One switch.** Moving in parts was rejected: the language would change again and again, and an agent would see a mix of
   forms in the mods. The core, `_sandbox` and `_sandbox-r56` switch together, because the core is shared. The best moment is
   right after a release of the mods, so that no release has to be repaired in two syntaxes.
2. **The new compiler grows on the branch `next`, in a folder of its own**, the git worktree `~/Repos/HoI4/hsl-next`. The folder
   `hsl` stays on `develop`, and the mods build with it until the switch. Then `next` is merged into `develop`. Changed by the user
   after the tickets were cut; the first answer was one folder for both branches.
3. **Order of the steps.** A step is done when copies of both mods have gone through the script and build without an error.

   | Step | Content                                                                                       |
   |------|-----------------------------------------------------------------------------------------------|
   | 1    | tests in the console of the game, the tool that compares `.txt`, the reference output         |
   | 2    | `hsl.toml`, project index, contents of folders and blocks, error messages; still the old forms |
   | 3    | objects: `self`, `as`, headers                                                                |
   | 4    | variables, parameters and results, enums, external flags                                      |
   | 5    | comparisons, variables in arguments, `raw` and lines that do nothing                          |
   | 6    | macros, addresses and repeated blocks in `.include`                                           |
   | 7    | `guide.md`, `--find`, `--explain`, the second run of the trial                                |
   | 8    | the switch                                                                                    |

   So the first build of the mods runs in step 2, almost on the sources as they are. When a step finds a deliberate case
   that has no form, the work on that rule stops and the user decides.
4. **The script starts from the current sources every time.** What it cannot know (words of the enums, reasons of the external
   flags, names of objects where a made-up one reads badly) stands in a file of decisions beside it. Nobody edits the
   copies by hand. The mods may change until the last day, and their sources are frozen only for the session of the switch.
5. **The switch changes no behaviour of the game.** A mistake that the new compiler finds in a mod is fixed before the
   switch, in the old source, by a normal commit with a line in the changelog. The same holds for two `ai_will_do` or
   `completion_reward` blocks: the test in the console shows which of them the game reads, and the script keeps exactly
   that. If the second block does nothing today, it becomes a ticket of the mod.
6. **Proof.** A tool compares the old and the new `.txt` as trees and allows only these differences:
   - other names of temps, one to one inside a definition;
   - assignments of parameters and results at calls;
   - a temp array emptied at the start of a definition;
   - a comparison of two numbers that is gone;
   - merged blocks.

   Any other difference stops the switch. After it, one observer run of each mod must show no new line in `error.log`.
   Names of persistent variables and numbers of enums stay, so saved games should go on.
7. **Python code that knows the old syntax changes in the same session.**
   - The generators of the core are rewritten by hand. Their new output must build into the same `.txt` as their old output
     after the script.
   - Every `check_*.py` that stays prints how many places it looked at. The number must be the same before and after, or
     `problems: 0` proves nothing.
   - `check_if_else.py`, `check_loop_temps.py`, rule 1 of `check_focus_splices.py` and `compile_hand_copy.py` go away.
   - Old scripts that made one edit (`add_*`, `fix_*` and the like) are deleted. The history of git keeps them.
   - The rule `compile-after-hsl.md` changes in the same commit as the sources.
8. **Condition of the switch**, from the second run of the trial (12 tasks, 5 runs each): there is a decision for every mistake
   that nothing reported, and in every task at least 4 of 5 runs reach the right code in at most 3 builds. The numbers
   are a guess of the agent. If a task fails, the guide, a message or a form changes and only that task runs again.
9. **Other users of HSL.** Version 0.2.0 has one language: no editions, no mode for old code. A project without `hsl.toml` gets
   an error that says that it was written for HSL 0.1 and names the script and the last old version, `v0.1/v0.1.5`. The
   general part of the script (`THIS`, `PREV`, comparisons, `raw`, addresses) is published with HSL; the part about our mods
   lives in the core. The ReadMe gets a short section about the move.

Details for the specification, chosen by the agent and not discussed:

- A session on HSL and a session on a mod can run at the same time, because they use different folders.
- The worktree has no virtual environment of its own. Python comes from `hsl/venv`, so nothing is installed twice.
- The first change of the compiler on `next` is the error about a missing `hsl.toml`. The mods get that file only at the switch, so
  the new compiler run on a mod by mistake writes nothing and cannot spoil it.
- `.scratch/` and `CONTEXT.md` are committed to `develop` before `next` begins. From then on the specification and the tickets change
  only on `next`; the copy on `develop` stays old until the merge.
- A temp array that a definition reads and does not fill was filled by its caller. The script reports such an array, because
  emptying it would change the meaning silently; it belongs into `vars chain:`.
- A script counts as "made one edit" when no rule, page of the GDD or check uses it. Still used are
  `analyze_war_focus_targets.py`, `export_focus_graphs.py`, `disable_ai_for_national_focuses.py`, `generate_focus_includes.py` and
  `copy_cw_fuse_includes.py`. `gen_vanilla_*` and the other `disable_ai_*` and `enable_ai_*` may be wanted after a patch of the
  game: ask the user before deleting these. A script that stays and writes HSL has to write the new form.

Tests in the console for step 1, collected from all tickets:

- a temp survives a hop and a call, in both directions; parameters stand on this, so it comes first;
- which of two `ai_will_do` and which of two `completion_reward` blocks in one focus the game reads;
- `PREV` inside `PREV:`;
- whether `=` of a trigger with a number means "equal" or "at least";
- an assignment to a temp inside `OR:` and `NOT:` of a trigger;
- math with `clamp` in `common/on_actions`, in a file without other errors.

Facts behind the decisions:

- Copies of the sources, built with the compiler of today outside the mod folder, give the same `.txt` as the mods, byte for
  byte: 371 files in 16 s for `_sandbox`, 568 files in 24 s for `_sandbox-r56`, whose vanilla root is Rt56.
- The generated `.txt` is not in git, so the reference output has to be made and kept for the comparison.
- 123 commits of `_sandbox` and 138 of `_sandbox-r56` touched the sources in the 30 days before.
- 13 of the 17 checks of `_sandbox` and 14 of the 16 of `_sandbox-r56` name source files. Those that were run print only the
  number of problems.
- The arc descriptions (`docs/scenarios/*.toml`, 19 and 23) hold no HSL. `build_scenario_catalog.py` writes old forms, among
  them `PREV` and `THIS`, and its test reads conditions in the old syntax.
- All scripts in `.scratch/scripts` of both mods are in git.
