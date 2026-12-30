# 05 - Scope model

Label: wayfinder:grilling
Type: grilling
Status: resolved
Blocked by: 01, 02

## Question

How does HSL code name the country or state it works with, so that a reference never changes its meaning silently?
Decide:

- whether every scope change can bind a name (as `for x in ...` does) and what the syntax is;
- whether raw `THIS`, `PREV` and `FROM` stay allowed (about 1400 uses in the sources of `_sandbox`), are limited or are
  forbidden;
- how the compiler knows which blocks change scope (`PREV:`, `capital_scope:`) and which do not (`limit:`);
- how a loop variable is resolved after any scope change, which fixes the bug of mod tickets 61 and 63;
- how a wrong number of steps is caught when every keyword is valid (cases s2, s3, s7), and what `ROOT` means in an
  effect whose callers have different ones (case s8);
- how a read tells a global from a variable of the current country, and `global.threat` from a typo (cases s5, s6);
- whether a trigger or effect used in a scope that does not support it is an error, and what the starting scope of a
  file, a scripted effect and an `.include` payload is.

## Answer

Settled with the user on 2026-12-30 in two rounds. Every object has a name that never changes its meaning; the compiler
works out the `THIS`, `PREV` and `PREV.PREV` it emits.

```python
# Today                                     # New HSL
is_rival_of_PREV:                           is_rival_of(viewer = PREV):
  THIS in PREV.rivals[]                       self in viewer.rivals[]

review():                                   review(ROOT):
  var:rival:                                  var:rival as r:
    if any_owned_state->is_core_of(PREV):       if any_owned_state->is_core_of(self):
      PREV.score += 1                             self.score += 1
    if is_rival_of_PREV():                      if is_rival_of(self):
      ROOT.count += 1                             ROOT.count += 1
```

1. **Names only.** `THIS` and `PREV` are errors in `.hsl`, `.hml` and `.include` sources. The one place for `PREV` is a
   header (point 5). Allowing them "where they are clear" was rejected: a `PREV` with the wrong number of steps is valid
   code, and nothing can catch it. Closes cases s1, s2, s3 and s7.
2. **Binding.** `as` names the object of any block that changes scope: `var:rival as r:`, `any_owned_state as s:`,
   `capital_scope as cap:`. Loops stay as they are: `for c in every_country():`. A name is needed only when the object is
   referred to. An arrow hop `r->has_war_with(c)` makes no name, and `c` on its right still means `c`.
3. **`self`** is the object on which a definition, or a block that the game starts (`available`, `completion_reward`, an
   event), began. It stays the same after every hop.
4. **`ROOT` and `FROM`** do not move with hops, so they stay, wherever the game sets them. A scripted effect or trigger
   that uses them lists them in its header: `review(ROOT, FROM):`. The compiler checks that every caller has them, through
   all levels of calls. A call from a hook without a country `ROOT`, such as `on_startup`, is an error. Case s8.
5. **The object of the caller.** `is_rival_of(viewer = PREV):` names it. The call passes it: `c->is_rival_of(self)`. If
   `PREV` at the call is another object, the build fails; the compiler does not insert a hop to repair it. The game has
   no parameters, so a header takes only `ROOT`, `FROM` and `name = PREV`. Anything else gets a clear error (case r2).
   Widened later by "Variable rules", point 4: the header of a scripted effect also takes parameters and results.
6. **Which blocks change scope** comes from a table: the CWTools rules plus a short list of corrections in HSL. A block
   that is in neither is an error when a name from outside is used inside it, because one missed change moves every
   path. A correction is one line.
7. **The wrong kind of object** is an error: a country trigger inside `any_owned_state`. When the kind is unknown, as in
   `var:x`, the check is skipped. "Variable rules" decides whether a variable declares its kind.
8. **`global.`** A name has one home. If it is written with `global.` anywhere, or is a global of the game
   (`global.threat`), reading it without `global.` is an error that shows the right form. Cases s5 and s6.
9. **Macros** behave as functions. The body sees its parameters, its own names, and `self`, the object that the macro is
   called on. `ROOT`, `FROM` and names of the caller come in as arguments and keep their meaning.
10. **`.include`.** A payload sees `self`, and `ROOT` and `FROM` if the game sets them there. The compiler counts the hops
    of the vanilla blocks on the way in. A navigation line can name such a block, `every_country as c:`, and this
    changes nothing in the vanilla text.
11. **Strings.** Names work in brackets: `[self.GetTag]`, `[?r.honor]`. `THIS` and `PREV` are errors there too. `.yml` files
    are not touched.
12. **One meaning per name.** A name must not be bound again in a nested block, and must not equal a variable of the same
    definition, a word of the game or a tag. Blocks side by side may reuse it.
13. **The implicit object stays.** `add_stability(0.1)` and `honor < 5` act on the innermost block, as in the game. The
    catalogue has no mistake of this kind. Changed by "Trial of the new syntax": inside a block whose object has a name an
    effect or a write says whose it is.

Facts behind the decisions:

- Inside `PREV = { }`, `PREV` is the object that was left; vanilla relies on it about 100 times, and uses `PREV.PREV` as an
  argument 426 times. So a path to any named object can be computed. Read from scripts, not tested in the game.
- In the compiled `.hsl` of `_sandbox` about 2600 uses of `THIS` and `PREV` point inside their own definition. 74 point one
  level up at the caller, never deeper, in 19 definitions (82 in 21 for `_sandbox-r56`): 2 effects, the rest triggers.
- `ROOT` is used by 19 of 409 scripted effects and 126 of 641 scripted triggers of `_sandbox`, `FROM` by 21 and 4.
- No name in `_sandbox` is used both with and without `global.`; no script of vanilla, Rt56 or the mods uses `self`.

Left to other tickets: `FROM == THIS` (case s4) and an object related to itself, to "Comparisons".
