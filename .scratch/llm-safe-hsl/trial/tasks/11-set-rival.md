Write in `common/scripted_effects/rivals.hsl` the effects `set_rival` and `clear_rival`. They run on a country. `rivals[]` (kind country) and `rivalry[]`
(kind number) are declared arrays of a country with three slots, `last_rival` is a declared variable of a country (kind country).

- `set_rival` gets the slot, the new rival and an intensity (50 when the caller says nothing). If the country has this rival in some slot
  already, or the new rival does not exist any more, nothing happens. Otherwise the slot is filled, our country gets the
  opinion modifier `national_rival` towards the rival, and the rival gets the opinion modifier `named_as_rival` towards us.
- `clear_rival` gets the slot. If the slot holds somebody, `last_rival` remembers them, our opinion modifier is taken away, and the slot holds nobody and
  has the intensity 0.
- An effect `rival_from_war()` calls `set_rival` for slot 1 with the strongest enemy. `get_strongest_enemy() -> enemy` exists already and gives a country
  or nobody.

Names of the game: `country_exists(<country>)`, `add_opinion_modifier: target(<country>) modifier(<name>)`,
`remove_opinion_modifier: target(<country>) modifier(<name>)`.
