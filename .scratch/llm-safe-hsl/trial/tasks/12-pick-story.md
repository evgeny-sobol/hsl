Write in `common/scripted_effects/stories.hsl` the effect `pick_story()`. It runs once at the start of the game on one country.

- There are four stories with the numbers 1 to 4. The declared global variable `story` (kind number) gets the number of the picked one, 0 when none fits.
- Story 1 fits when Germany exists, story 2 when Italy exists and has more than 10 factories, story 3 when Japan is at peace with China (tag CHI),
  story 4 always except in the DLC-free game (`has_dlc("Waking the Tiger")` is needed).
- Each story that fits has the same chance.
- The variable `story_strength` (declared, global, number) becomes the number of fitting stories divided by 4, plus 0.1 for story 1 only.
- Then a random owned state of the country that runs the effect, with one of the state categories `metropolis` or `megalopolis`, gets a military factory that
  is built at once, and the political advisor slot is made free with `clear_slots`, which takes a list `slots` with one word: `political_advisor`.

Names of the game: `country_exists(<country>)`, `num_of_factories`, `random_owned_state` with `limit`, `is_in_state_category(<category>)` for this task,
`add_building_construction: type(arms_factory) level(1) instant_build()`, `clear_slots: slots[...]`.
