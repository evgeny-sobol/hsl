The game got a patch, and the build failed:

```
common/national_focus/usa.include:4:7: error[address-count]: the block has 4 `else_if` now, not 3
      else_if[2 of 3]:
      ^
  blocks: [0] line 210 limit has_idea = USA_isolation
          [1] line 214 limit has_idea = USA_isolation_2
          [2] line 219 limit has_idea = USA_isolation_new
          [3] line 224 limit has_idea = USA_isolation_3
          of common/national_focus/usa.txt of the game

failed: 1 error in 1 file, no .txt was changed
```

The file `common/national_focus/usa.include`:

```python
focus_tree:
  focus[id = USA_war_powers_act]:
    completion_reward:
      else_if[2 of 3]:                 # the case of USA_isolation_3
        set_country_flag(usa_isolation_over)
```

Correct the file.
