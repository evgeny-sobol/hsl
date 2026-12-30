The build failed:

```
common/scripted_effects/feud.hsl:12:16: error[ambiguous-owner]: whose `honor` is meant? After `r->` it would be the one of `r`
      r->judge(honor)
               ^
  names here: self (the country that runs `feud`, line 9), r (the rival, line 11)
  similar: self.honor, r.honor

failed: 1 error in 1 file, no .txt was changed
```

The file `common/scripted_effects/feud.hsl`:

```python
vars country:
  rival: country
  honor: number
  verdict: number
# judge(other_honor) lowers the opinion of the country that runs it when the other side has less honor than itself.
judge(other_honor):
  if other_honor < honor:
    &verdict -= 1
feud():
  if rival != 0:
    var:rival as r:
      r->judge(honor)
```

`feud()` lets the rival judge the country that runs `feud()`. Correct the file.
