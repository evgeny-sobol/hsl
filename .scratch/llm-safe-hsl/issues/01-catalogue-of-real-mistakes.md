# 01 - Catalogue of real mistakes

Label: wayfinder:task
Type: task
Status: resolved
Blocked by: none

## Question

Which language-level mistakes have really been made in HSL, and how often? Collect them from the tickets, the commits
and the `check_*.py` scripts of both mods, and from the `fix:` commits of this repo. For each class record: a minimal
HSL example, what it compiles to today, what the game does with it, the source (ticket or commit), and the number of
places it touched. Mark design mistakes as such and leave them out of the acceptance list.

The result is the acceptance list of the specification: each example must be rejected or impossible to write.

Seeds found while charting (compiler probes of 2026-12-30 and mod tickets):

- A loop variable compiles to `THIS` after a scope change that is not a loop: with `x` from `for x in every_country()`,
  `PREV: add_stability(x)` gives `PREV = { add_stability = THIS }`. Mod tickets 61 and 63.
- Unknown names compile: `has_goverment(fascism)`, `add_politcal_power(50)`.
- `&honor = 5` followed by `honor += 3` writes to two different variables.
- An undeclared variable compiles: `if honr > 7`.
- `has_stability < 0.25` and `date > 1939.1.1` become `check_variable`.
- `FROM == THIS` becomes `check_variable` and is never true (`check_scorer_self_exclusion.py`).
- An `else` without its `if` compiles (`check_if_else.py`).
- A called effect overwrites the temp variable of the caller's loop (`check_loop_temps.py`).
- Effects under `common/on_actions/`, a splice at the wrong indent: mod tickets 01 and 17.
- Bare-word enum values in a variable are all equal; `clamp` math blocks fail in `on_actions`: mod tickets 27 and 02.
- The same top-level name defined twice in one file compiles.

## Answer

The acceptance list is [the catalogue](../catalogue/README.md): 24 minimal cases with sources and numbers of places, and a
script that compiles them (`catalogue/check.py`). The compiler of today accepts 22 of them. It rejects two, which stay
in the list as regression cases.

- Scope mistakes dominate: about ten of about twenty-five incidents, one of them in 382 places. All are valid script for
  the game, so nothing reports them. Only one of these classes, the loop variable after a hop, is a compiler bug; the
  others are a wrong keyword or a wrong number of steps by the author.
- Next come a missing `global.`, words used as values, and argument forms that the game rejects.
- Typos and a forgotten `&` have one small incident each, an unknown variable has none. They are probably undercounted:
  `error.log` shows a wrong name, and it is fixed before anybody writes a ticket.
- The seed "the same top-level name defined twice" has no incident except a duplicate event id.
- Design mistakes are listed under "Left out" and are not cases.
- What the game does comes from the tickets of the mods. Nothing was run in the game.

## Comments

2026-12-30, from "Comparisons": there were 27 cases. Case c2 was removed, because `game.log` shows that its code works.
