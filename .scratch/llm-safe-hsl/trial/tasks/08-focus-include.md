Change a file of the game with `common/national_focus/usa.include`. The part of `common/national_focus/usa.txt` that matters:

```
focus_tree = {
	id = usa_focus
	focus = {
		id = USA_war_powers_act
		ai_will_do = {
			factor = 1
			modifier = {
				factor = 0
				has_war = yes
			}
		}
		available = {
			has_political_power > 50
		}
		completion_reward = {
			if = {
				limit = { has_idea = USA_neutrality_act }
				remove_ideas = USA_neutrality_act
			}
			if = {
				limit = { has_idea = USA_undisturbed_isolation }
				swap_ideas = { remove_idea = USA_undisturbed_isolation add_idea = USA_undisturbed_isolation_2 }
			}
			if = {
				limit = { has_idea = USA_undisturbed_isolation_2 }
				remove_ideas = USA_undisturbed_isolation_2
			}
		}
	}
	focus = {
		id = USA_selective_training_act
		ai_will_do = {
			factor = 1
		}
	}
}
```

Wanted:

- `USA_war_powers_act`: the computer never picks it while the world tension (`global.threat`, 0 to 1) is below 0.2. After completion the
  country loses 10 honor (`honor` is a declared variable of a country). In the case that removes `USA_undisturbed_isolation_2` the country also gets the flag
  `usa_isolation_over`.
- `USA_selective_training_act`: after completion the country gets 0.05 war support. The focus needs more than 25 political power.

Names of the game: `has_political_power`, `add_war_support(<number>)`, `set_country_flag(<flag>)`.
