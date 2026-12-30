Write the scripted effect `review_rival()` in `common/scripted_effects/rivals.hsl`. It runs once a month on a country.

- The variable `rival` of the country holds its rival, or nobody. Without a rival nothing happens.
- For every state that the rival owns and that is a core of our country, our `rivalry` grows by 2.
- If the rival is at war with a country that has a government of our ideology group (use `has_government(fascism)` for this task, only
  fascist countries count), our `rivalry` grows by 1, once.
- `rivalry` stays between 0 and 100.
- The rival itself gets `rival_reviews` + 1.

`rival`, `rivalry` and `rival_reviews` do not exist yet. Declare them in the same file.

Names of the game: `every_owned_state`, `any_owned_state`, `any_enemy_country`, `is_core_of(<country>)`, `has_government(<ideology>)`.
Library: `$clamp_variable(_var_, _min_, _max_)` writes to `_var_`.
