When a country declares war, it loses honor. Write the effect in `common/scripted_effects/honor.hsl` and the hook in
`common/on_actions/honor.hsl`.

- The effect `charge_declaration()` runs on every country of the world, one after another, called from the hook.
- A country that is a friend of the target (`is_ally_with`, but not the target itself) gets -5 opinion of the attacker with
  `add_opinion_modifier` and the modifier `broken_peace`.
- The attacker loses 20 honor, once, or 40 if it had a non-aggression pact with the target.
- Honor is a declared variable of a country (kind number). It stays between -100 and 100.

Names of the game: hook `on_declare_war`; `is_ally_with(<country>)`, `has_non_aggression_pact_with(<country>)`,
`add_opinion_modifier: target(<country>) modifier(<name>)`.
Library: `$clamp_variable(_var_, _min_, _max_)` writes to `_var_`.
