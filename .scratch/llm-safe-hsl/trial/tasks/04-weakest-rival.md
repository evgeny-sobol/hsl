A country has three rivals in the declared array `rivals[]` (kind country) with their intensities in `rivalry[]` (kind number). A slot
that holds nobody has 0 in `rivals[]`.

Write in `common/scripted_effects/rivals.hsl`:

1. An effect that finds the used slot with the lowest intensity and gives back the slot and the intensity. It must be possible to
   say that one slot is skipped. If no used slot is left, the slot is -1.
2. An effect `make_room()` that goes over all countries. For each country that has all three slots in use, it finds the weakest slot
   but never slot 0, and frees it if its intensity is below 20. A freed slot holds nobody and has the intensity 0. The country that
   runs `make_room()` counts the freed slots in its declared variable `freed_slots`.
