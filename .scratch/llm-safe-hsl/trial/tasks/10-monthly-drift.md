Every month each country moves towards a normal honor. Create what is needed: files, declarations, hooks.

- `honor` and `honor_home` are variables of a country, both from -100 to 100. `honor_home` is drawn once at the start of the game, from
  -30 to 30, and `honor` starts with the same value.
- Every month `honor` moves by a tenth of its distance to `honor_home`, at least by 1, and never beyond `honor_home`.
- A country whose honor is below -50 gets the idea `pariah`; when honor is -50 or more, the idea is removed. Do not add an idea that the
  country has already.

Names of the game: hooks `on_startup` (runs once, no country) and `on_monthly` (runs on every country, ROOT is this country);
`add_ideas(<idea>)`, `remove_ideas(<idea>)`, `has_idea(<idea>)`.
Library: `$clamp_variable(_var_, _min_, _max_)` writes to `_var_`.
