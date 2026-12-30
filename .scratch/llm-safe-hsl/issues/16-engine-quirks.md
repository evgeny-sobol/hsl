# 16 - Engine quirks

Label: wayfinder:grilling
Type: grilling
Status: resolved
Blocked by: 02, 07, 09

## Question

Some code is right by the documentation and the CWTools rules, and the game still rejects it or reads 0. How does the
compiler know, and who keeps that knowledge right? Decide:

- how each of the three known cases is rejected, or compiled in a form that works: a temp name, `var:` or an array element
  where the game wants a tag or a scope (case a1), a math block in `common/on_actions/` (f2), a math block that starts from
  `arr^num` (f7);
- where such rules live: in the corrections ("Project index"), in the table of folders and blocks ("File structure
  rules"), or in the compiler;
- what proof an entry needs (a line of `error.log` or `game.log`, a console test) and whether it names the version of the
  game;
- who checks the entries after a patch of the game, and how a mod adds one before HSL does;
- which blocks change the scope although the sources say otherwise ("Scope model").

From "Reference for agents": a trap that the compiler cannot see belongs in the guide. Decide for each quirk whether it is an
error, a line of the guide, or neither.

## Answer

Settled with the user on 2026-12-30 in one round. Only one of the three cases is a quirk of the game. An argument that wants
an object takes a variable as well, and the compiler finds the form that the game accepts. What HSL knows better than its
sources stands in one list of corrections, each with a proof.

```python
# New HSL                      # Compiled
add_opinion_modifier:          # var:rival = { PREV = { add_opinion_modifier = {
  target(rival)                #     target = PREV  modifier = feud } } }
  modifier(feud)
has_war_with(rival)            # has_war_with = var:rival
```

```toml
# corrections.toml, in this repo
[[correction]]
name = "create_production_license"
argument = "target"
variable = false
game = "1.20.2"
proof = "error.log: Malformed token: var:sandbox_ec_partner"
```

1. **f2 and f7 are no quirks.** They are follow-on errors: after a wrong line the game replaces every math block below it in
   the same file with 0. No rule forbids such math. The real causes, an unknown name and a definition in the wrong folder,
   are errors already ("Project index", "File structure rules"). Both cases left the catalogue. The exact form of f2 is
   tested once in the game before the implementation; if it fails in a file without other errors, it becomes a
   correction.
2. **An object from a variable in an argument.** The author writes the name, `target(rival)` or `has_war_with(rivals[0])`.
   The compiler writes `var:x` where the game is known to take it: the CWTools rules say so, a script of a lower layer does
   it, or a correction with a proof. Otherwise it enters the object and comes back, as `set_rival()` does by hand today.
   `var:` in an argument is an error that shows the line without it; it stays only for the block `var:rival as r:`. Closes
   case a1: the mistake cannot be written, and a gap in the table costs only a longer `.txt`.
3. **A number from a variable in an argument** has no such way round. If neither the rules, nor a script of a lower layer,
   nor a correction shows a variable there, it is an error that says that the argument takes a written number.
4. **One file of corrections** in this repo holds all such knowledge, as data. The code of the compiler has no rule about a
   single word of the game. The structure words of "Project index" (`limit`, `else_if`) and the blocks that change the
   object stand there too. Three such blocks are missing in the table: `any_country_with_original_tag`,
   `all_country_with_original_tag` and `every_faction_member`.
5. **Every correction names a proof and the version of the game.** A proof is a line of a script of the game, a line of
   `error.log`, or a test in the console with its result. A line of `error.log` counts only when it is the first error of its
   file. A test of this repo rejects an entry without these fields.
6. **After a patch** the command that compares the table with the installed game ("Project index", point 8) also lists the
   corrections that the new game contradicts or no longer needs. The others stay valid; they do not expire with the
   version. The person who updates HSL runs it. A build only prints the one line that the game is newer.
7. **A mod cannot add corrections.** Both repos belong to the user, so an entry in HSL is one line of work, and a list in
   `hsl.toml` would be an easy way for an agent to switch a check off. Nothing else lets a build pass, see "Marking
   deliberate exceptions".
8. **Other traps.**

   | Trap                                                                            | Where it goes     |
   |---------------------------------------------------------------------------------|-------------------|
   | inside `on_declare_war` the new war is not visible yet, `has_war_with` is false | guide             |
   | a country is an ally of itself; its subjects and its overlord are allies too    | guide             |
   | an event can get the same random numbers in every new game                      | guide             |
   | 0 in a country variable prints the tag of the current country in a text         | guide             |
   | the case of the letters in the name of an `.include` differs from the game file | error             |
   | a `.yml` file without a BOM, which the game skips silently                      | error             |
   | removing a value that an array does not hold writes a line to `error.log`       | nowhere, harmless |

Details for the specification, chosen by the agent and not discussed:

- The hop of point 2 is only for a variable. An object name (`as`, `for`, `self`) becomes a path of `PREV` as before, and the
  game takes that in every argument that wants an object.
- If the variable holds 0, the hop finds no object: an effect does nothing and a trigger is false. The compiler adds no test
  for it.
- A message about an argument that takes no variable does not mention corrections, for the same reason as point 7.

Facts behind the decisions:

- f7: the log of 2026-12-11 (`_sandbox-r56`) starts with `Invalid effect 'clear_country_flag'` in line 406 of
  `99_sandbox_scenarios.txt`. All four math blocks of the file stand below it (lines 725, 731, 990 and 996 of a rebuild with the
  compiler of today) and all four fail, also the plain `{ value = eligible_max add = 1 }`. The same form as f7,
  `{ value = copy^num subtract = 1 }`, is in `99_sandbox_scripted_effects.txt` now and gives no error.
- f2: the first `Invalid effect` of `99_sandbox_on_actions.txt` is in line 67, the 11 failing blocks start at line 125. The
  folder has 10 math blocks today without an error, but none of them has `clamp`.
- Documentation of the game: "If a math expression fails to parse properly, it will be replaced with the value 0.0". The page
  "Rivals System" of the GDD already noted that errors of math follow a malformed token in the same file.
- a1: `error.log` has `Malformed token` for a bare temp name in `has_opinion`, and for `var:` in `create_production_license`,
  `add_opinion_modifier` and `remove_opinion_modifier`.
- Of 124 triggers and effects whose only argument is an object, the CWTools rules allow a variable in 6. The scripts of the
  game or of Rt56 use `var:` in 21, our mods in 24 (`has_guaranteed` 42 times, which no lower layer does).
- All `.include` names match the case of their source today, and all 10 `.yml` files of each mod have a BOM.
- The random numbers of events: two games logged the same rolls in the pick event (mod ticket 114). An inference, so the guide
  says "can".

Found in the mods, not changed: the comments in `core/common/macros.hml` (`$add_honor`, `$add_tyranny`) and in
`99_sandbox_scenarios.hsl`, and the pages "Rivals System" and "Scenarios" of the GDD, blame the form of the math.
