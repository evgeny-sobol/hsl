# 09 - File structure rules

Label: wayfinder:grilling
Type: grilling
Status: resolved
Blocked by: 01, 02

## Question

Which structural mistakes does the compiler reject, and how does it know the structure? Decide:

- whether a folder defines what may stand at its top level (mod ticket 01);
- the attachment of `elif` and `else`, duplicate definitions, and effects inside triggers and the reverse;
- how an `.include` proves that a payload landed in the intended block (mod ticket 17).

From "Project index": a name that a lower layer defines in another file is an error already. Still open are duplicates
inside the project (case f6), and which places besides `on_actions` the game merges, so that the same name is legitimate
there.

## Answer

Settled with the user on 2026-12-30 in one round. HSL keeps a table of folders and blocks, built from the CWTools rules:
what stands at the top level of a folder, what each block holds, and how often a field may appear.

```python
# common/national_focus/usa.include
focus_tree:
  focus[id = USA_war_powers_act]:
    completion_reward:             # the block exists: add lines to it
      my_reward()
      else_if[5 of 6]:             # numbers start at 0, so this is the last of six
        log("x")
  +completion_reward:              # error: focus_tree has no field completion_reward
    log("x")
```

1. **The folder decides the top level.** `common/on_actions` holds only `on_actions:`, `common/scripted_effects` only
   effects, `events` only events. A folder that neither the game nor a base mod has (`common/scripted_effect/`) is an
   error. When the folder exists but the table does not cover it, its top level is not checked. Closes case f1.
2. **A block decides its contents.** The table says that a block holds triggers, effects or a list of fields.
   - An effect among triggers, a trigger among effects and an unknown field (`availabe:`) are errors. Closes case f5.
   - A field is known when the table has it, or when the scripts of a lower layer use it in the same kind of block. So a
     field that a patch adds does not break the build. The corrections win over both.
   - Names that are a trigger and an effect (`if`, `log`, `set_temp_variable`) are legal in both.
   - The contents of a block that the table does not cover are not checked.
3. **An `.include` follows the same rules at the place of insertion.** Each line that we add must be legal in the block where
   it lands. `+completion_reward` directly under `focus_tree` is an error. The vanilla text around our lines is not
   checked. Closes case f4.
4. **`elif` and `else` belong to the `if` or `elif` right before them** at the same indent. Blank lines and comments may stand
   between. Anything else is an error, also `else` after `while` or `for`, which Python allows. Navigation into an `else`
   block of vanilla in an `.include` stays. Closes case f3.
5. **Duplicate definitions in the project are errors** that show both places, in one file or in two. Containers, which the
   game merges, may repeat: `on_actions` and its hooks, `ideas`, `characters`, `opinion_modifiers`, `leader_traits`,
   `technologies`, decision categories. What stands inside them is still checked: two ideas with one name are an error.
   Closes case f6.
6. **A field that may appear once and is written twice is an error.** In an `.include` this also covers `+x:` where the block
   already has an `x`; the message offers `x:` without the plus. `modifier`, `option` and `prerequisite` may repeat. Fields
   that vanilla itself repeats are not reported.
7. **An address must name one block.** When several blocks fit a name, the number or an attribute (`focus[id = X]`) is
   required, and an attribute that fits several blocks is an error. A number is written with the count: `else_if[5 of 6]:`.
   When a patch adds or removes such a block, the build fails instead of hitting another one.

Details for the specification, chosen by the agent and not discussed:

- Numbers start at 0 and the count is of the file in the lower layer, before any edit of this `.include`. Both are as the
  compiler numbers blocks today.
- The count is not a full proof: a patch that swaps two blocks, or removes one and adds another, keeps the count.

Rejected: an address by a word inside the block (`if[contains = X]`). Only 67 of the 111 numbered addresses have a word that
no sibling has.

Facts behind the decisions:

- The CWTools rules have a path for about 120 folders, the cardinality of fields and the contents of blocks, for example
  `completion_reward` at most once, `prerequisite` any number of times.
- 22 names are both a trigger and an effect in the documentation of the game.
- No duplicate definition exists in our mods today, only containers.
- `focus_tree` has no direct `completion_reward` in any file of the game or of Rt56, so point 2 does not make f4 legal.
- `+completion_reward:` adds a second block in 351 places of `_sandbox` and 428 of `_sandbox-r56`. `game.log` proves that
  the second one runs (`sc_focus BRA_tribunal_de_seguranca_nacional`). Whether the first one runs too is not proven.
- `_sandbox-r56` gives 134 focuses a second `ai_will_do`, for example in `abdacom_shared_branch.include`, although its GDD
  page "Civil Wars" says "never a second block". Which of the two the game reads is not known. Not fixed here.
  Vanilla has 27 focuses with two `ai_will_do`.
- Other repeated fields from `+x:`: `trigger` of events 5, `timeout_effect` 4, `available`, `immediate` and `abort` 2 each in
  `_sandbox`; `trigger` 5, `available` 3, `immediate` 3, `on_activate` 2, `timeout_effect` 2 in `_sandbox-r56`.
- Several blocks fit an address without a selector in 33 places of `_sandbox` and 61 of `_sandbox-r56`. The compiler takes
  the first one silently. Numbered addresses: 67 and 44.
