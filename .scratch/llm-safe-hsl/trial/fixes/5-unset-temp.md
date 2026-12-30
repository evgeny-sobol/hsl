The build failed:

```
common/scripted_effects/rivals.hsl:8:31: error[unset-temp]: `best_score` is read here, but nothing has set it on the first pass of the loop
    if r != 0 and rivalry[i] < best_score:
                               ^
  `best_score` is set in line 9, inside this `if`
  why: the game would read 0

failed: 1 error in 1 file, no .txt was changed
```

The file `common/scripted_effects/rivals.hsl`:

```python
vars country:
  rivals[]: country
  rivalry[]: number
  main_rival: country
# The rival with the lowest intensity becomes the main rival, if its intensity is above 10.
pick_main_rival():
  for r, i in rivals[]:
    if r != 0 and rivalry[i] < best_score:
      best_score = rivalry[i]
      best = r
  &main_rival = 0
  if best_score > 10:
    &main_rival = best
```

Correct the file.
