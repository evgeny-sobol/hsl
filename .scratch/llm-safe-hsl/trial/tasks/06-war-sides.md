In the hook `on_civil_war_start` (ROOT is the old country, FROM the new one) three effects of different files should know which countries
have just split:

- `common/scripted_effects/sides_a.hsl`: `recount_civil_wars()` counts all countries that take part in a civil war into the declared global
  variable `civil_war_sides`. A country counts when `has_civil_war()` holds or when it is one of the two new sides, because the game
  does not show the new war yet. It calls `log_new_side()` for each country that counts only because it is a new side.
- `common/scripted_effects/sides_b.hsl`: `log_new_side()` writes a text with `log`, and gives the country the flag `fresh_side`. It writes the
  number of new sides in the same text.
- `recount_civil_wars()` is also called once a month from `on_monthly`. Then there are no new sides, and only `has_civil_war()` counts.

About fifteen more effects, written later by other people, will need the list of the new sides at any depth. Write the two effects,
the declarations and `common/on_actions/sides.hsl` with both hooks.
