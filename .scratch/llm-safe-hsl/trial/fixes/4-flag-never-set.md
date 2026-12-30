The build failed:

```
common/on_actions/honor.hsl:6:12: error[unset-flag]: nobody sets the flag `expelled_by_leader`
        if has_country_flag(expelled_by_leader):
                            ^
  similar: no flag has a similar name

failed: 1 error in 1 file, no .txt was changed
Run `compiler.py --explain unset-flag` for more.
```

`compiler.py --explain unset-flag` prints:

```
unset-flag
The project reads a flag that no script sets, so the condition is never true.
Set the flag where the thing happens:
  set_country_flag(expelled_by_leader)
A flag that is meant to come from outside the project is declared with a reason:
  flags external:
    some_flag = "why nobody here sets it"
That is a decision of the user. Ask; do not declare it on your own.
```

The file `common/on_actions/honor.hsl`:

```python
on_actions:
  on_leave_faction:                    # ROOT left the faction of FROM
    effect:
      if ROOT != FROM:
        # A member that the leader threw out costs the leader honor.
        if has_country_flag(expelled_by_leader):
          clr_country_flag(expelled_by_leader)
          FROM.&honor -= 15
        else:
          ROOT.&honor -= 10
```

No other file of the project names this flag. Make the build pass, or say what you need.
