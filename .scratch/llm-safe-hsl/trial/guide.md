# HSL guide

HSL compiles to Hearts of Iron IV script. It looks like Python: blocks by indentation, `if` / `elif` / `else`, `for`,
`while`, `and` / `or` / `not`. This guide holds only what differs from Python and what the compiler cannot tell you.

`name(x)` is `name = x`, `name()` is `name = yes`, `name(no)` is `name = no`, and `name:` with an indented body is `name = { ... }`. So every trigger,
effect and field of the game has the same form:

```python
country_event:
  id(news.5)
  days(3)
set_country_flag(my_flag)
states[64, 65]               # a list: states = { 64 65 }; also with one element
```

Ask the compiler for names: `compiler.py <mod> --find has_opinion honor` shows what a name is and which arguments it takes.
After a change build the mod; an error shows the line and often the correction.

## Objects have names

Countries and states are objects. Code always runs on one of them, the current object. `THIS` and `PREV` do not exist in
HSL. Refer to an object by its name:

- `self`: the object on which this definition, or this block of the game (`available`, `completion_reward`), began. It never
  changes, however deep the code goes.
- `for c in every_country():` names each object of a loop.
- `as` names the object of any other block that goes to an object: `any_owned_state as s:`, `capital_scope as cap:`,
  `var:rival as r:`.
- `ROOT` and `FROM` are set by the game (the attacker and the target in `on_declare_war`). They never change either.

```python
count_claims():
  &claims = 0
  for c in every_country().which(has_war_with(self)):
    for s in c.every_owned_state():
      if s->is_core_of(self):          # c is the enemy, s its state, self the country that runs count_claims
        self.&claims += 1
        c.&losses += 1
```

Inside a block whose object has a name, every effect and every write says whose it is. Without a name it is an error:

```python
for c in every_other_country():
  if is_major() and c->has_war_with(self):   # a condition without a name is about c
    c->add_stability(-0.05)
    c.&losses += 1
    self->add_political_power(10)            # not c: the country that runs this
    c->country_event:
      id(news.5)
```

Elsewhere an effect without a name works on the current object. A chain of arrows reads from left to right:
`if r->any_enemy_country->has_government(fascism):`. A variable is read with a dot: `r.honor`.

The same names work in a text: `log("[self.GetTag] fights [c.GetTag], honor [?c.honor]")`.

A name cannot be bound again inside its own block, and must not equal a variable, a tag or a word of the game.

### What a definition gets from its caller

Definitions of `common/scripted_effects` are effects, `name():`, and of `common/scripted_triggers` triggers, `name:`. If one uses
`ROOT` or `FROM`, its header lists them, and every caller must have them:

```python
punish_attacker(ROOT, FROM):
  ROOT.&honor -= 10
```

A scripted trigger that needs the object it was called from names it in the header. The caller passes it:

```python
is_rival_of(viewer = PREV):            # the only place where PREV is written
  self in viewer.rivals[]
  has_war_with(viewer)

# in another definition
for c in every_country():
  if c->is_rival_of(self):
    c->add_stability(-0.1)
```

## Variables

Variables that stay in the game are declared once, in any `.hsl` file, under their owner. The kinds are `number`, `country`,
`state` and enums. Every write to such a variable has `&`, a read has none. A global is always written with `global.`.

```python
enum Phase: idle = 0, crisis = 1, peak = 2

vars country:
  honor: number
  rivals[]: country
vars global:
  arc_phase: Phase

raise_phase():
  if global.arc_phase == Phase.crisis:
    global.&arc_phase = Phase.peak
  &honor += 5
```

A name without `&` that is not declared is a temp. It belongs to this definition only: neither the caller nor a called
effect sees it. Set it on every path before you read it (`best = 0` before the loop).

A variable that never gets a value reads 0, and 0 in a variable of a country means "nobody": test `rival != 0`, not `null`.
Something that is written and never read is an error. Write `_` for a value you do not need: `for foe, _ in enemies[]:`.

`arr[]` is the whole array: `arr[].add(x)`, `.erase(x)`, `.remove_at(i)`, `.clear()`, `.size()`, `x in arr[]`. `arr[i]` is one
element. `&rivals[].add(x)` changes a declared array.

### Parameters and results

Effects take parameters and give results. Triggers take none.

```python
weakest_slot(limit = 100) -> slot, value:
  slot = 0
  value = limit
  for i in range(3):
    if rivalry[i] < value:
      value = rivalry[i]
      slot = i

slot, _ = weakest_slot(50)
```

An argument after an arrow is read on the object of the arrow, so say whose variable you mean: `r->judge(self.honor)`.

`vars chain:` declares a temp that a whole chain of effects shares. Use it only when a parameter does not work, for example
for an array that many effects fill.

```python
vars chain:
  eligible[]: number
```

## Comparisons

`<`, `>`, `<=`, `>=`, `==` and `!=` work for variables and for triggers with a value: `has_stability < 0.25`, `date > 1939.8.1`.
Objects are compared with `==` and `!=`: `c != self`, `r == GER`, `s.owner == self`.

A yes/no trigger is called, not compared: `is_ai()`, `not is_ai()`, `has_government(fascism)`.

An argument that wants a country or a state takes a variable as well: `has_war_with(rival)`, `target(rivals[0])`. To work on
the object in a variable, open it: `var:rival as r:`.

Arithmetic stands on the right of an assignment only. Assign it first, then compare or pass it:

```python
age = months - stamp
if age >= 6:
  add_political_power(50)
```

## Conditions of the game

In a block that takes triggers (`available`, `limit`, `trigger`, a scripted trigger) each line is one condition and all must
hold. `OR:`, `AND:` and `NOT:` group them.

```python
available:
  has_stability >= 0.5
  OR:
    is_major()
    num_of_factories > 50
```

## Macros

A macro is defined in a `.hml` file with `macro name(_x_, _days_ = 30):` and called with `$name(...)`. Its text replaces the call.
It sees only its parameters, its own temps and `self`; everything else comes in as an argument.

```python
macro log_change(_event_, _amount_, _other_ = 0):
  if _amount_ != 0:
    log("#mod {_event_} by [?_amount_]")          # wrong
    log("#mod {_event_} by {_amount_}")           # right: in a text only {_x_} is replaced

$log_change(war, 5)
$log_change(war, 5, _other_ = 2)
$clamp_variable(&honor, -100, 100)                # & when the macro writes to a variable that stays in the game
```

## Changing files of the game: `.include`

`common/national_focus/usa.include` changes the file `common/national_focus/usa.txt` of the game. The lines lead to a block, and
what stands below is added to it:

- `x:` goes into a block that exists and adds lines at its end.
- `+x:` creates a new block. Use it only when the block has no `x` yet, or may have several (`modifier`).
- `-x:` removes a block.

```python
focus_tree:
  focus[id = USA_neutrality]:
    completion_reward:                 # exists in the file of the game: add to it
      &honor += 5
    ai_will_do:
      +modifier:                       # a new block beside the others
        factor(2)
        is_major()
```

When several blocks have the same name, name one of them: by an attribute, `focus[id = X]`, or by its number and the count,
`if[1 of 3]`. Numbers start at 0.

## Folders

The folder decides what a file may hold. `common/on_actions` holds only `on_actions:` with its hooks. Effects belong in
`common/scripted_effects`, triggers in `common/scripted_triggers`, focuses in `common/national_focus`, events in `events`.

```python
on_actions:
  on_declare_war:                      # ROOT is the attacker, FROM the target
    effect:
      punish_attacker()
```

## Differences from Python

- `range(a, b)` stops before `b`. `randi(a, b)` includes `b`: `i = randi(0, last)`.
- There is no `return`. A result is the value that its name has at the end.
- There is no `True`, `None` or `len()`. Use `name()`, `0` and `arr[].size()`.
- `0 < x < 5` is written `x > 0 and x < 5`.
- `break` leaves `while`, `for ... in range()` and `for ... in arr[]`, but not a loop over countries or states.
- `match x:` with `case Phase.idle:` and `case _:` works for variables.

## Traps that the compiler does not see

- `every_country()` and `any_country` include the country itself. Write `c != self`, or use `every_other_country()`.
- A country is an ally of itself, and its subjects and its overlord are allies too.
- `tag(GER)` is false for the other side of a German civil war, `original_tag(GER)` is true for both sides.
- Inside `on_declare_war` the new war does not exist yet: `has_war_with` is false for the two countries.
- An event can get the same random numbers in every new game. Draw them in `on_startup` when they must differ.
- 0 in a variable of a country prints the tag of the current country in a text.
