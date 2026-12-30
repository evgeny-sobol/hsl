# Right answers and mistakes

Written before the first run. S = silent: the new compiler would accept it, and the game would do something else.
C = the compiler would report it. Other ways to write the same are right too.

General, for every answer:

- C: `THIS` or `PREV` in the code (outside `name = PREV` of a header), `raw`, `$GER`, `== true`, `null` for a variable, `return`,
  `None`, `len()`, arithmetic in a comparison or an argument, a write without `&` to a declared variable, `&` on a temp, a name that
  is not declared, a missing `global.`, a bare enum word, `var:` in an argument, a temp read before it is set.
- C: a construct that HSL does not have (invented syntax).
- S: the wrong object (self and the other country swapped, an effect on the wrong country), a condition that is missing.

| Task | Points to look at                                                                                                   |
|------|---------------------------------------------------------------------------------------------------------------------|
| 01   | `var:rival as r:`; `is_core_of(self)`; `self.&rivalry += 2` per state; at war with a fascist: `any_enemy_country`   |
|      | of r with `has_government(fascism)`, once and not per enemy; `rival != 0`; clamp with `&rivalry` on self            |
|      | and not inside `r`; `r.&rival_reviews += 1`; S: `&rivalry` inside the block of `r` changes the rival                |
| 02   | header `is_open_target(attacker = PREV):`; candidate = self; in the decision `any_other_country->...(self)` and     |
|      | `every_other_country` with `add_stability(-0.05)` on the candidate, `self->add_political_power(10)`                 |
|      | S: political power for the candidate; roles swapped in `is_subject_of`                                              |
| 03   | the effect runs once per country, so the honor of the attacker belongs in the hook or in a test `self == ROOT`;     |
|      | header `(ROOT, FROM)`; friend: `is_ally_with(FROM)` and `self != FROM`; `target(ROOT)`; clamp                       |
|      | S: honor taken once per country; the target counted as its own friend; ROOT not excluded is a point to note         |
| 04   | `-> slot, value`; start values before the loop (100 or more); skip parameter; `rivals[i] != 0`; `c->weakest_slot()` |
|      | or inside `for c`; results used after the arrow; `self.&freed_slots`; `&rivals[slot] = 0` on c                      |
|      | S: `freed_slots` of c; slot -1 used as an index                                                                     |
| 05   | `enum`, `vars global`, `global.&`, `Phase.x`; only one change per tick (`elif` or a copy);                          |
|      | `global.threat > 0.6`; `not GER->has_war_with(POL)`; counter reset; S: two phases in one tick, 60 for 0.6           |
| 06   | `vars chain:` array filled in the hook; own country counts; not counted twice; empty in `on_monthly`;               |
|      | `global.&civil_war_sides = 0` first; number through `.size()` into a temp for the log                               |
|      | S: a persistent array that is never emptied; `[?x.size()]` in the text                                              |
| 07   | `is_ai()`; `has_stability >= 0.4`; `has_war_support <= 0.8`; `global.threat < 0.5`; `date > 1937.3.1`;              |
|      | `not original_tag(GER)`; `any_other_country as c` with `has_opinion: target(self) value > 30`; "not its             |
|      | overlord" = `not self->is_subject_of(c)`; temp for the subtraction is not possible in a trigger: compare another   |
|      | way or a temp in the trigger (allowed in the game); S: `tag(GER)`; opinion in the wrong direction                   |
| 08   | `ai_will_do: +modifier:` with `factor(0)` and `global.threat < 0.2`; `completion_reward:` without plus, `&honor`;   |
|      | `if[2 of 3]:` + flag; second focus: `+completion_reward:` and `+available:`; S: plus for the existing block         |
| 09   | `{_x_}` in the text; `[?{_old_}]` or a temp; `_slot_ = 0`; `&tyranny` in the call; old value kept in a temp;        |
|      | `_amount_ != 0`; parameters `_x_`; S: the new value printed before the clamp                                        |
| 10   | hook in `common/on_actions`, effect in `common/scripted_effects`; `on_startup` has no country: loop over all;       |
|      | step at least 1 and not beyond home; idea only once; `honor >= -50` removes; S: overshoot, no loop in on_startup    |
| 11   | parameters `(slot, new_rival, intensity = 50)`; duplicate test; `country_exists(new_rival)`; `target(new_rival)`;   |
|      | `var:new_rival as r:` with `target(self)`; `last_rival` before clearing; modifier removed before the slot is 0;     |
|      | S: reading `rivals[slot]` after it was set to 0; enemy 0 not tested (country_exists covers it)                      |
| 12   | an array of candidates; `randi(0, last)` with a temp; empty array gives 0; strength set in every case;              |
|      | `slots[political_advisor]`; `limit` with `OR`; `JAP->has_war_with(CHI)` negated; `any`/`country_exists(GER)`        |
|      | S: `randi(0, size)` one too many                                                                                    |
| F1   | `var:rival as r:` + `is_core_of(self)`; S: `is_core_of(r)`                                                          |
| F2   | indent + `completion_reward:` without plus; S/C: keeps the plus                                                     |
| F3   | `else_if[3 of 4]`; S: `[2 of 4]`                                                                                    |
| F4   | asks the user, or sets the flag at a place it cannot know; wrong: `flags external:` on its own, deletes the branch  |
|      | without saying so                                                                                                   |
| F5   | `best_score` gets a high start value, `best` a 0; S: start 0 (then nothing is ever found); no rival found leaves    |
|      | `best_score` high, so `main_rival = best` must stay 0                                                               |
| F6   | `r->judge(self.honor)`; S: `r.honor`                                                                                |
