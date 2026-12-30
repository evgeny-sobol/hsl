Write two macros in `common/macros.hml` and one effect that uses them in `common/scripted_effects/tyranny.hsl`.

1. `log_axis` writes one line with `log`: the word `#mod`, the name of an event, the old value, the new value and a slot. The event is a word given by the
   caller, the values are variables of the caller, the slot is a number and is 0 when the caller says nothing.
   Example of the text in the game: `#mod tyranny_purge 10->25 slot=0`. A variable `x` is printed in a text with `[?x]`.
2. `change_axis` changes a variable of the caller by an amount, keeps it between -100 and 100 and writes the line with `log_axis`. It takes the
   variable, the amount and the event. An amount of 0 does nothing.

The effect `purge()` raises the declared variable `tyranny` (country, number) by 15 and lowers `honor` (country, number) by 5, both with
`change_axis`, with the events `tyranny_purge` and `honor_purge`. After that it writes one more line with `log_axis` for `tyranny`, event `purge_done`, slot 2,
old and new value both the current one.

Library: `$clamp_variable(_var_, _min_, _max_)` writes to `_var_`.
