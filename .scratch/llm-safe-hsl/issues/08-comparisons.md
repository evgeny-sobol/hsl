# 08 - Comparisons

Label: wayfinder:grilling
Type: grilling
Status: resolved
Blocked by: 01, 02, 07

## Question

What do `a < b` and `a == b` mean when the left side is a variable, an engine trigger with an operator
(`has_stability`, `date`), a scope (`FROM`), a country tag or a token? Decide whether the compiler picks the right form
from the project index or the author writes different syntax for each, and what happens to the workarounds in use
(`$compare`, `raw`, `tag(FROM)`). A scope on the right of a variable (`rivals[0] == PREV`) is legitimate and common.

Added after "Scope model": names replace `THIS` and `PREV`, so case s4 is now `FROM == self`. Decide also what happens to an
object related to itself: `r->has_war_with(r)` can be proved wrong, `original_tag(self)` is legitimate, and
`any_country` may return the country itself (mod ticket 82).

Added after "Variable rules": the kind of a variable is known in most places, so the compiler can tell a number, a
country, a token and an enum word (`Phase.peak`) apart. A country may be compared with 0, which means "nobody".

Added after "Project index": the compiler knows every tag, ideology, state and id, and the kind of each argument that the
CWTools table covers. `has_government = SWE` is legitimate, because the argument may be an ideology or a tag.

## Answer

Settled with the user on 2026-12-30 in one round. There is one set of operators. The compiler knows from the project
index and from the kinds of variables what stands on each side, and writes the form that the game needs.

```python
# New HSL                      # Compiled
has_stability < 0.25           # has_stability < 0.25
has_stability >= 0.25          # NOT = { has_stability < 0.25 }
r.has_stability < 0.5          # <r> = { has_stability < 0.5 }
date < 1939.8.1                # date < 1939.8.1
honor < 5                      # check_variable = { honor < 5 }
c != self                      # NOT = { <c> = { tag = <self> } }
r == GER                       # <r> = { tag = GER }
rivals[0] == r                 # check_variable = { rivals^0 = <r> }
has_opinion:
  target(r)
  value > 5                    # value > 5, an argument of the trigger
```

1. **Triggers and variables share the operators.** A name that is a trigger compiles to the trigger, a variable to
   `check_variable`. A trigger knows only `<`, `>` and `=`, so `>=`, `<=` and `!=` become a `NOT` of the opposite. The right
   side may be a variable, as in the game. Inside the block of a trigger its own arguments (`value`, `ratio`, `progress`,
   `days`) are compared as arguments. `$compare`, `$has_stability`, `$date` and `raw` are no longer needed for
   comparisons. Closes case c1.
2. **Objects** are compared with `==` and `!=`: `c != self`, `r == GER`, `s.owner == self`. The order of the sides does not
   matter. The compiler writes `tag` for countries, `state` for states and `check_variable` when one side is a variable;
   that variable always goes on the left. `<` and `>` between objects are errors. Closes case s4.
3. **`tag(GER)` and `original_tag(GER)` stay.** `tag(GER)` asks about the current object. `original_tag` is another
   question: a side of a civil war has a tag of its own and keeps the original tag.
4. **An object related to itself is an error** when both sides are provably the same object: `self == self`,
   `r->has_war_with(r)`. This holds for comparisons and for every trigger and effect that relates two countries.
   Exceptions such as `original_tag(self)` are listed in the corrections. A loop such as `every_country()` may return the
   country itself; that is no error, and the reference for agents says so.
5. **Other triggers cannot be compared.** `is_ai == true`, `has_government == fascism` and `if honor:` are errors that show
   the right line: `is_ai()`, `has_government(fascism)`, `honor != 0`. They are not translated silently, or one check
   would have two spellings. A name on the right that cannot be read as a variable is an error.
6. **`null`.** A comparison of a variable with `null` is an error that offers `!= 0`: a slot that holds 0 exists, so
   `rival != null` would be true for it. A variable that was never written reads 0, so `== 0` covers both. `x = null`,
   `arr[] == null` and `has_variable(x)` stay.
7. **Numbers.** Two numbers that meet in a macro after substitution (`-5 != 0`) are compared by the compiler, and the
   branch that cannot run is dropped. In ordinary code two numbers are an error. `5 > honor` is legal and is turned
   around. `0 < x < 5` stays an error; the message offers `x > 0 and x < 5`.

Detail for the specification, chosen by the agent and not discussed: `==` between a trigger and a number uses
`check_variable` when the documentation lists the name as a variable too, because it is not known whether `=` of such a
trigger means "equal" or "at least". For other triggers it is an error.

Facts behind the decisions:

- The game documents 88 triggers that can also be read as variables of the same name (`has_stability`, `num_divisions`,
  `surrender_progress`). So case c1 may work today for these. It cannot for `communism > 0.3`, `air_base < 10`,
  `has_army_experience` or `has_government == fascism`. The trigger form is right for all of them.
- The base game never writes `>=` or `<=` in a trigger. It has variables on the right of a trigger, for example
  `has_political_power < SOV_purge_event_pp_to_avoid_regular`.
- `_sandbox` calls `$compare` 24 times and has 186 `raw` lines, 119 of them for `focus_progress`.
- Source comparisons in `_sandbox`: 477 with 0, none of a variable with `null`, about 330 of an array element with an
  object, 330 compiled ones of two numbers.
- No trigger that relates two countries is given `THIS` directly, in `_sandbox` or in the base game, so point 4 finds
  nothing in that form today. The form through `PREV` was not searched.
- A number on the left of `check_variable` works. `$add_tyranny(-5, tyranny_election)` compiles to `var=-5 value=0`, and
  `game.log` has `tyranny_election -30.50->-35.50 d=-5.00`. Case c2 of the catalogue was wrong and is gone.
- One probable live case of s4 in `_sandbox`: `mate != sandbox_side_mate_a`
  (`common/scripted_effects/99_sandbox_scripted_effects.hsl:620`) compiles to `var=THIS`. The leader of a faction may
  then fill both slots of allies. Not tested in the game, and not fixed here.
