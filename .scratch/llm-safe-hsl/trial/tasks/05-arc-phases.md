A story of the mod goes through the phases "smolder", "crisis", "peak" and "ended". The phase and the number of months in this phase are
the same for the whole game. Nothing of this exists yet.

Write in `common/scripted_effects/arc.hsl` the declarations and the effect `tick_arc()`, which runs once a month:

- the counter of months grows by 1;
- from smolder to crisis after 6 months;
- from crisis to peak after 12 months, or at once when the world tension is above 60 %;
- from peak to ended when Germany and Poland are not at war with each other;
- a change of the phase sets the counter to 0 and writes the text `phase changed` with `log`;
- nothing happens in the phase ended.

Write also a scripted trigger `is_arc_hot` in `common/scripted_triggers/arc.hsl`: the phase is crisis or peak.

Names of the game: the variable `global.threat` is the world tension from 0 to 1.
