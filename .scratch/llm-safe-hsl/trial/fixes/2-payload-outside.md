The build failed:

```
common/national_focus/usa.include:6:3: error[wrong-block]: `completion_reward` is not a field of `focus_tree`
  +completion_reward:
  ^
  lands in: focus_tree (common/national_focus/usa.txt:3 of the game)
  belongs in: focus. Line 2 opens `focus[id = USA_neutrality]`, which has a `completion_reward` already (usa.txt:210)

failed: 1 error in 1 file, no .txt was changed
```

The file `common/national_focus/usa.include`:

```python
focus_tree:
  focus[id = USA_neutrality]:
    ai_will_do:
      +modifier:
        factor(0)
  +completion_reward:
    &honor += 5
```

Correct the file.
