# 52 - The checks of the mods read the new language

Status: ready-for-agent
Type: task
Blocked by: 49

## What to build

Every `check_*.py` that stays works on the new sources and prints how many places it looked at. The number is the same
on the old sources and on the converted copies, because `problems: 0` alone would also come from a check that
recognises nothing any more.

`check_if_else.py`, `check_loop_temps.py`, the first rule of `check_focus_splices.py` and `compile_hand_copy.py` are
deleted. So are the old scripts that made one edit, `add_*`, `fix_*` and the like; git keeps them. A script that stays
and writes HSL writes the new form.

The work stays off the branch that the mods use until the switch.

Waits for: "The guide and the whole catalogue".

## Acceptance criteria

- [ ] For each check the count of places before and after is noted here, and they are equal or the difference is
      explained.
- [ ] Each check still finds a mistake that is planted in a copy.
- [ ] Before deleting, the user has seen the list; `gen_vanilla_*` and the `disable_ai_*` and `enable_ai_*` scripts
      are asked about by name.
- [ ] The scripts that a rule, a page of the GDD or a check uses are kept, among them `analyze_war_focus_targets.py`,
      `export_focus_graphs.py`, `disable_ai_for_national_focuses.py`, `generate_focus_includes.py` and
      `copy_cw_fuse_includes.py`.

## Sources

- Specification: [spec.md](../spec.md), "Moving the mods".
- Decisions and facts: [Migration of the mods](12-migration-of-the-mods.md).
