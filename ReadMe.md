# HSL - HoI4 Scripting Language

**A Python-like language that compiles to Hearts of Iron IV (Clausewitz) script.**

Modding HoI4 means writing deeply nested, verbose `key = { ... }` blocks by hand - no arithmetic, no real control flow, no reuse. HSL lets you write compact, readable code with variables, expressions, loops, conditionals, `match`, arrays, and macros, then compiles it down to the exact vanilla script the game expects.

```python
# HSL
modifier:
  f = clamp(1 - opinion@FRA / 100, 0.0, 2.0)
  factor(f)
```

compiles to:

```perl
# HoI4 script
modifier = {
    set_temp_variable = {
        f = {
            value = { value = 1  subtract = { value = opinion@FRA  divide = 100 } }
            clamp = { min = 0.0  max = 2.0 }
        }
    }
    factor = f
}
```

## Features

- **Arithmetic expressions** with full operator precedence and parentheses - `+ - * / % **`, plus `sqrt`, `abs`, `round`, `clamp`. Compiles to nested accumulator value-blocks, no manual temp-variable scaffolding. An expression belongs on the right of an assignment (`x = a * 2`, `&x += a * 2`): HoI4 rejects an inline value-block in a comparison, a trigger or an effect argument, so HSL reports `if a - b < 12` or `factor(1 + x)` as an error. Assign the expression to a temp variable first.
- **Line continuations** - a trailing operator (`+ - * / % ** = ==` ...) or an explicit `\` joins the next physical line into one logical expression (Python-style). Safe inside strings and full-line comments.
- **Control flow** - `if` / `elif` / `else`, `while`, `break`, `pass` (an empty branch), and `match` / `case` (with `|` patterns and a `_` default). `break` leaves the innermost `while` / `for ... in range()` / `for ... in arr[]` loop, also from inside a `match` arm; engine scope loops such as `every_country()` cannot be broken out of.
- **Conditions** - `and` / `or` / `not` with parentheses; comparisons `== != < > <= >=` compile to `check_variable` (`<=`, `>=` and `!=` use its long form with `compare`). Against a country tag, `original_tag == $GER` is the plain trigger `original_tag = GER` and `!=` wraps it in `NOT`; a tag has no order, so `<` / `>` against one are errors. `x == null` / `x != null` test whether a variable exists.
- **Loops** - numeric `for x in range(...)`, scope iteration `for c in every_country()`, and indexed array iteration `for value, index in arr[]`. `range(start, end, step)` follows Python: `end` is exclusive and a negative step counts down (`range(10, 0, -1)` runs 10..1). The step must be a non-zero number literal, because the loop direction is fixed at compile time; use `while` for a variable step.
- **Arrays** - add / erase / remove_at / pop / clear / resize, indexing, size, min/max, `rand` / `rand_idx`, and `in` / `not in` membership tests. `arr[] = null` clears an array; `arr[] == null` / `arr[] != null` test whether it is empty.
- **Variables** - temp by default; a leading `&` marks persistent. Compound assignment, `++`/`--`, tuple assign (`a, b = 1, 2`; assigned left to right, so a swap `a, b = b, a` is rejected), `null` clearing. `+=` / `-=` / `*=` / `/=` compile to `add_to_variable` and friends (`add_to_temp_variable` for a temp), and the stdlib macros `$clamp_variable(&var, min, max)` (persistent) and `$clamp_temp_variable(var, min, max)` (temp) clamp in place. With a scalar or variable on the right, these are the portable replacement for a `set_variable = clamp(...)` math block, which the engine rejects inside `common/on_actions/`; an arithmetic right side (`&x += a * 2`) still compiles to a math block.
- **Random values** - `var = rand()` (engine default range), `var = randi(min, max)` (integer, `max` inclusive) and `var = randf(min, max)` (float); the statement forms `randi(var, min, max)` and `rand(var)` do the same.
- **Scoped calls** - `scope->trigger(arg)`, multi-level chains `A->B->C(x)`, block form `scope->name:`, country-tag heads (`$GER->...`), `scope->$macro(args)`, and `var:` / `token:` / `mtth:` / `event_target:` prefixes.
- **Trigger sugar** - `trigger(a | b | c)` -> OR (`any of`), `trigger(a & b & c)` -> AND (`all of`). `name()` is `name = yes`, and a `true` / `false` argument becomes `yes` / `no`. `name[a, b, c]` is a list trigger, `name = { a b c }` (e.g. `owns_any_state_of[64, 65]`).
- **Macros** - compile-time expansion with default arguments, optional params via `if defined(_p_):` (with `elif` / `else`, all resolved at expansion time against the arguments the caller passed), `{param}` brace-interpolation inside identifiers, and a reusable standard library (`macros/stdlib.hml`, loaded before project macros). A macro whose body is one expression is a *value macro*: with `macro twice(_x_):` and the body `_x_ * 2`, `y = $twice(a + 1)` assigns `(a + 1) * 2`. Only a value macro takes an arithmetic argument; an ordinary macro may put its argument into a trigger or a name, so pass it a variable.
- **LINQ-style filtering** - `every_country().which()`.
- **Scorers** - `get_highest_scored_country`, `get_sorted_scored_countries`.
- **`raw` escape hatch** - pass verbatim Clausewitz through untouched for anything HSL doesn't model natively.
- **`.include` delta system** - inject changes into, add blocks to, and remove blocks from vanilla HoI4 files without copying them. See [`.include` deltas](#include-deltas).
- **Editor support** - [`udl_for_notepad++.xml`](udl_for_notepad++.xml) User-Defined Language for Notepad++ (`.hsl` / `.hml` / `.include`).
- **Build profiling** - [`profile_build.py`](profile_build.py) profiles a `--force` build of a mod; see [Profiling a build](#profiling-a-build).

See [`demo.hsl`](demo.hsl) for a full showcase of every construct.

### Line continuations

Long expressions can span multiple lines. Two forms:

```python
# 1) Trailing operator (most common) - the line ends with an operator
f = 1.5 * (mtth:democracy_factor + mtth:fascism_factor) /
    (2 * mtth:democracy_factor + mtth:communism_factor + mtth:fascism_factor) * 2

# 2) Explicit backslash
g = 10 + 20 + \
    30 + 40
```

Joining runs before the indenter, so the continuation line's indentation is ignored and never produces a spurious statement break. A `#` comment on a continued line is stripped first; full-line comments and content inside `"..."` strings are never treated as continuations.

### `.include` deltas

An `.include` file mirrors the vanilla path of the file it changes (`common/ideas/GER.include` changes `common/ideas/GER.txt`) and compiles to a `.txt` of the same name: the full vanilla file with the delta applied. Its lines form a tree by indentation:

- `name:` navigates into the existing vanilla block `name = { ... }`. Lines under it that are not headers are HSL, compiled and injected at the end of that block.
- `+name:` creates a new block `name = { ... }` there; everything below it is the new block's content.
- `-name:` removes the existing block `name = { ... }` from the parent.
- A selector picks one of several blocks with the same name: `name[2]:` is the third one (0-based), `focus[id = GER_rhineland]:` the first one whose direct `id` is `GER_rhineland`. Selectors work with `name:` and `-name:`.

```python
focus_tree:
  focus[id = GER_rhineland]:
    ai_will_do:
      +modifier:
        factor(2)
        is_major()
  -focus[id = GER_obsolete]:
```

Because `name:` navigates, an HSL block written directly under a navigated header needs `+` (`+hidden_effect:`). HSL control flow is the exception: `if` / `elif` / `else`, `while` and `for` lines are payload, and an `else:` that follows a payload `if ...:` or `elif ...:` line at the same indentation is the HSL `else`. An `else:` header anywhere else navigates into a vanilla `else = { ... }` block.

When an include navigates into an `abort` block of an AI strategy plan, a flat vanilla `abort = { ... }` is first wrapped as `abort = { OR = { ... } }` (several conditions are grouped in an `AND` inside it), so `abort:` / `OR:` can add another branch without changing what the vanilla conditions mean.

## Status

HSL is under active development and was built to power [a personal HoI4 AI mod](https://github.com/evgeny-sobol/hoi4-sandbox-mode), but it works for any HoI4 scripting. It targets HoI4 **v1.19.2**; because the compiler emits engine script, some constructs are best verified in-game.

# Running the HSL compiler

Two scripts live in the project root (`hsl/`):

- **`compiler.py`** - the compiler. A single pass: finds every `.hsl`/`.include` file in the target folder, compiles them to HoI4 script (`.txt`) next to the sources, applies `.include` deltas to vanilla files, and removes orphaned `.txt` files. Every generated `.txt` starts with a `# Generated by HSL ...` marker line, and only files with that marker are ever removed, so hand-written `.txt` files (for example a full vanilla override) are safe. Macros (`.hml`) are picked up both from the compiler's `macros/` folder (the standard library) and from the target folder. Nested git checkouts (such as a `core/` submodule) are skipped during compilation, macro discovery, and orphan pruning.
- **`watcher.py`** - a background watcher. Monitors `.hsl`/`.hml`/`.include` files in the target folder (skipping nested git checkouts) and the standard library in `macros/`, and re-runs `compiler.py` automatically on every save, including a save made while a build is running. On a failed build it beeps and brings the console to the foreground. It is a wrapper around `compiler.py`, not a separate compiler.

> `watcher.py` is **Windows-only** - it uses `ctypes.windll` to control the console window. `compiler.py` is cross-platform.

## Setting up the environment

You need Python 3 and one package - `lark`.

```
# from the project root (where compiler.py and requirements.txt live)
python -m venv venv
venv\Scripts\activate           # Windows
# source venv/bin/activate      # Linux/macOS

pip install -r requirements.txt
```

`requirements.txt` pins `lark==1.3.1` - the version the grammar was verified against. Using a different version is not recommended: LALR parser behavior can differ between Lark releases.

## Running the compiler

```
python compiler.py [target_dir] [vanilla_root] [--force | -f]
```

- **`target_dir`** - folder with your `.hsl`/`.include` sources. Optional, defaults to the current folder (`.`). Scanned recursively.
- **`vanilla_root`** - the game's root folder (the one that contains `common/`, `events/` and so on), not the `common/` folder itself. Needed only for `.include` deltas; without it, `.include` files are skipped and plain `.hsl` files still compile normally.
- **`--force` / `-f`** - full rebuild, ignoring the incremental mtime check.

The positional argument order is fixed: `target_dir` first, then `vanilla_root`. Surrounding quotes on paths are stripped automatically (handy for Windows paths with spaces).

Exit code: `0` on success, `1` on a compilation error, `2` on invalid arguments (usable in scripts and CI).

### Examples

```
# compile the current folder, no .include deltas
python compiler.py

# a specific mod folder + vanilla files for .include
python compiler.py "C:\Games\...\mod\_sandbox" "C:\Games\...\Hearts of Iron IV"

# full rebuild
python compiler.py "C:\Games\...\mod\_sandbox" -f
```

> **Important:** after editing the compiler's Python files (grammar, transformers), the incremental build does not track them - run with `--force`, otherwise your changes won't be picked up.

## Running the tests

```
python tests/run_all.py
```

`run_all.py` runs every `tests/test_*.py`. Each file also runs on its own:

```
python tests/test_demo.py
python tests/test_regressions.py
python tests/test_include_payload.py
python tests/test_include_removal.py
python tests/test_single_line_targets.py
python tests/test_watcher.py
```

`demo.txt` is the committed golden output of `demo.hsl`. After an intended change to the generated code, regenerate it with `python tests/test_demo.py --update` and review the diff.

## Running the watcher (Windows)

```
python watcher.py [target_dir] [vanilla_root] [--interval SECONDS] [--force | -f]
```

Same arguments as `compiler.py` (quotes around paths are stripped the same way), plus:

- **`--interval`** - folder polling period in seconds (default `0.4`).

The watcher snapshots the modification times of all `.hsl`/`.hml`/`.include` files, and whenever something changes it invokes `compiler.py` with the same arguments. The snapshot is taken before the build, so a file saved while the build runs triggers another build; generated `.txt` files never trigger one. Stop with `Ctrl+C`.

### Example workflow

```
venv\Scripts\activate
python watcher.py "C:\Games\...\mod\_sandbox" "C:\Games\...\Hearts of Iron IV"
```

Leave the window open and edit `.hsl` in your editor - every save rebuilds the mod. On an error the watcher window pops to the front with a beep and shows what broke.

## Profiling a build

```
python profile_build.py <target_dir> [vanilla_root]
```

Runs a `--force` build under `cProfile`, prints the functions with the most own time and the `.include` pipeline functions by cumulative time, and writes the full report to `profile.txt` in the current folder.

## Editor support (Notepad++)

Import [`udl_for_notepad++.xml`](udl_for_notepad++.xml) via **Language -> User Defined Language -> Define your language... -> Import**. It covers keywords, builtins, scope prefixes (`var:` / `token:` / `mtth:` / `event_target:`), array methods, and country tags for `.hsl`, `.hml`, and `.include` files.
