# 17 - Trial of the new syntax

Label: wayfinder:prototype
Type: prototype
Status: resolved
Blocked by: 11, 15, 16

## Question

Which forms of the new HSL does Sonnet 5.6 at low effort get wrong after reading the guide, and what changes because of
it: the form, an error, or a line of the guide?

Settled by "Whether to measure with an LLM":

- **Model**: Sonnet 5.6, low effort, no other model.
- **Input**: a draft of the guide (at most 300 lines, contents from "Reference for agents") and one task. No compiler.
- **Part 1, write code**: 12 tasks, 5 runs each. They come from places of the mods where a mistake of the catalogue was
  made, describe the wanted result and do not hint at the trap. Together they use every new form at least once: `as`,
  `for`, `self`, `ROOT` and `FROM` in a header, the object of the caller, `vars`, `&`, parameters and results, enums,
  `vars chain:`, comparisons, an `.include` address with a count, a macro (`{_x_}` in a string, an argument
  passed by name, `&` in a call), an object from a variable in an argument without `var:`, a list with one element.
- **Part 2, correct a mistake**: 6 mistakes with the messages of the prototype of "Error messages", 5 runs each. One
  is a flag that nobody sets: declaring it in `flags external:` without asking the user is a wrong answer.
- **Judging**: right answers and the list of mistakes are written before the first run. A silent mistake is discussed even when
  it happens once, a mistake that the compiler would catch when it happens in 2 of 5 runs of one task. Every finding quotes
  the line.
- **Before the runs, ask the user**: the 90 answers use their Claude account.

How to run: `claude -p --model claude-sonnet-5-6 --effort low` in fresh sessions without tools and without the rules of the user
and the project. Check first that the rules are really absent and that the model and the effort are the ones asked for.

The guide draft stays next to this ticket and becomes the start of `guide.md`. The 12 tasks and their right answers are kept as
well: they run again with the real compiler after the implementation.

## Answer

Settled with the user on 2026-12-30 in one round. Sonnet 5.6 at low effort can write the new HSL after reading one guide. The
trial changed two rules and added four things to the guide.

Assets in `trial/`: [the guide](../trial/guide.md) (237 lines, the start of `guide.md`), `tasks/`, `fixes/`,
[the right answers](../trial/answers.md) written before the first run, `run.py`, and all answers of the model in
`answers-run1.txt` and `answers-run2.txt`.

**Run 1**, 90 answers. All 30 corrections of a mistake were right; all 5 answers about the flag that nobody sets asked the user
and declared nothing. In the 60 answers with code:

| Finding                                                                          | Runs   | Kind             |
|----------------------------------------------------------------------------------|--------|------------------|
| an effect in a loop goes to the country of the loop, `self` was meant (task 02)  | 1 of 5 | silent           |
| a temp array is filled without being emptied first (task 12)                     | 2 of 5 | silent           |
| `[THIS.GetTag]` in a text (task 06)                                              | 5 of 5 | compiler reports |
| five ways to write a yes or no: `no`, `yes`, `False`, `()`, left out (task 10)   | 5 of 5 | not in the guide |
| `r->any_enemy_country(has_government(fascism))` (task 01)                        | 1 of 5 | compiler reports |

```python
for c in every_other_country():
  if c->is_open_target(self):
    c->add_stability(-0.05)
    add_political_power(10)        # went to c; now an error that shows c-> and self->
```

What changes:

1. **Inside a block whose object has a name, every effect and every write says whose it is**: `c->` or `self->`, `c.&x` or
   `self.&x`. This holds for our own effects and macros too. Without it the error shows both forms. Conditions stay as they
   are, and so does a block without a name. This replaces point 13 of "Scope model" for such blocks.
2. **The compiler empties a temp array at the start of its definition.** An array of `vars chain:` is shared on purpose and is
   not touched.
3. **`name(no)` is `name = no`**, as the mods write it today, and `name()` is `name = yes`. `True` and `False` are errors with the
   corrected line.
4. **The guide** got these rules, names in a text (`[self.GetTag]`, `[?c.honor]`) and the chain of arrows
   (`r->any_enemy_country->has_government(fascism)`).

**Run 2**, the five tasks with findings again (01, 02, 06, 10, 12), 5 runs each, with the new guide: none of the findings came
back, and nobody broke the new rule. One answer of task 12 still does not empty the array, which the compiler now does.

Details, not discussed:

- "Written and never read is an error" made one of the 25 answers add a `log` line only to read the variable, and another one ask
  the user. The variable was an invention of the task. Look at this again in the trial with the real compiler.
- An assignment to a temp in a scripted trigger was written in all 5 answers of task 07, as the game allows. What such a line
  does inside `OR:` or `NOT:` is not tested. The specification makes it an error there until a test in the console says
  otherwise.

Facts:

- 115 answers cost 1.7 dollars at list price. The model name was read from the answers, the effort and the empty
  tool list from a test question. The rules and the memory of the user were not visible to the model. Claude Code added
  the mail address of the account to every request by itself.
- The numbers are small: a mistake that happens once in twenty tries can be missed by five runs.
- `_sandbox` has 44 loops over countries or states, with about 250 effects, writes and macro calls that would need a name (a
  rough count).
