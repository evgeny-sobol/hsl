The build failed:

```
common/scripted_effects/review.hsl:10:38: error[prev-in-source]: `PREV` is not allowed, name the object instead
      if any_owned_state->is_core_of(PREV):
                                     ^
  names here: self (the country that runs `review`, line 6)
  no name yet: the country of `var:rival:` (line 9); name it with `var:rival as r:`

failed: 1 error in 1 file, no .txt was changed
```

The file `common/scripted_effects/review.hsl`:

```python
# A country grows more hostile when the rival's land was once its own:
# the rival owns a state that is a core of the country that runs review().
vars country:
  rival: country
  tension: number
review():
  if rival != 0:
    log("review")
    var:rival:
      if any_owned_state->is_core_of(PREV):
        add_political_power(-5)
        self.&tension += 1
```

Correct the file.
