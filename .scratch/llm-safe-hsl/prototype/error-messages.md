# PROTOTYPE: error messages

Throwaway samples for the ticket "Error messages". "Today" is real output of the compiler of 2026-12-30, from copies
of the mods with one mistake put in. "New" is written by hand: nothing here is implemented.

## One mistake in three forms

Source: `:` is missing after an `if` in line 2938 of `soviet.include`.

Today. The line number counts from the start of the payload, so it points at line 2 of a file of 3059 lines:

```
Including: common\national_focus\soviet.include...
  Error in include soviet.include: Unexpected token Token('_NL', '\n  ') at line 2, column 64.
Expected one of:
	* OR_OP
	* COLON
	* AND_OP
```

Form A, one line:

```
common/national_focus/soviet.include:2938:70: error[missing-colon]: `if` needs `:` at the end of the line
```

Form B, a short block. The first line is the same as in form A:

```
common/national_focus/soviet.include:2938:70: error[missing-colon]: `if` needs `:` at the end of the line
      if not has_completed_focus(SOV_the_rightful_heir_to_the_empire)
                                                                     ^
  write: if not has_completed_focus(SOV_the_rightful_heir_to_the_empire):
```

Form C, JSON:

```
{"file": "common/national_focus/soviet.include", "line": 2938, "column": 70, "code": "missing-colon",
 "message": "`if` needs `:` at the end of the line",
 "write": "if not has_completed_focus(SOV_the_rightful_heir_to_the_empire):"}
```

## More samples in form B

### 1. An unknown name (case n1)

Today it compiles. New:

```
common/scripted_effects/flags.hsl:4:5: error[unknown-name]: no effect or macro is called `clear_country_flag`
    clear_country_flag(some_flag)
    ^
  similar: clr_country_flag, set_country_flag, modify_country_flag
  also at: lines 9, 31; common/on_actions/war.on_actions.hsl:12
```

### 2. `PREV` in the source (case s3)

Today it compiles. The compiler cannot know which object is meant, so there is no `write:` line. New:

```
common/scripted_effects/review.hsl:3:36: error[prev-in-source]: `PREV` is not allowed, name the object instead
    if any_owned_state->is_core_of(PREV):
                                   ^
  names here: self (the country that runs `my_effect`, line 1)
  no name yet: the country of `var:rival:` (line 2); name it with `var:rival as r:`
```

### 3. A comparison with `true`

Today it compiles. New:

```
common/scripted_effects/ai.hsl:3:6: error[trigger-compared]: `is_ai` is a yes/no trigger and has no value to compare
  if is_ai == true:
     ^
  write: if is_ai():
```

### 4. `null` for a variable

Today it compiles, to a check that a slot holding 0 passes. New:

```
common/scripted_effects/rivals.hsl:3:15: error[null-comparison]: the variable `rival` cannot be compared with `null`
  if rival != null and has_war():
              ^
  write: if rival != 0 and has_war():
  why: an empty slot holds 0 and still exists, so the check would be true for it
```

### 5. A payload outside its block (case f4)

Today it compiles. New:

```
common/national_focus/usa.include:4:3: error[wrong-block]: `completion_reward` is not a field of `focus_tree`
  +completion_reward:
  ^
  lands in: focus_tree (common/national_focus/usa.txt:3 of the game)
  belongs in: focus. Line 3 opens `focus[id = AAA_first]`: indent this line below it
```

### 6. A changed address

Today only the short name of the file, no line. New:

```
common/national_focus/usa.include:6:7: error[address-count]: the block has 7 `else_if` now, not 6
      else_if[5 of 6]:
      ^
  blocks: [0] line 210, [1] line 214, [2] line 219, [3] line 224, [4] line 229, [5] line 233, [6] line 240
          of common/national_focus/usa.txt of the game
```

### 7. A mistake that shows after a macro is expanded

Today: `Error: Macro 'x' expects ...` with no line at all. New. The first line is the place to fix:

```
common/scripted_effects/arcs.hsl:88:15: error[wrong-kind]: `$seed_rival` got a state for `_country_`, it needs a country
  $seed_rival(s, 65)
              ^
  macro: common/macros.hml:210, where `_country_` is used as a country in line 214
  names here: self (country), c (country, line 84), s (state, line 86)
```

### 8. A mistake inside the compiler

```
common/scripted_effects/arcs.hsl:88:3: error[internal]: the compiler failed here; this is a bug of HSL
  KeyError: 'limit' in modules/transformer.py:231
```

## A whole run

Failed. Exit code 1:

```
<the blocks above, separated by a blank line>

31 more errors are not shown: unknown-name 29 in 4 files, wrong-kind 2 in 1 file. Use --all to see them.
failed: 51 errors in 6 files, no .txt was changed
```

Clean. Exit code 0. Today a full build of `_sandbox` prints 382 lines:

```
removed: common/ideas/old_idea.txt (its source is gone)
ok: 371 files checked, 3 written, 1 removed
```
