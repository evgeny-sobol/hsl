# LLM-safe HSL

Label: wayfinder:map

## Destination

A specification, in this repo, of the changes to HSL that make an LLM's mistakes fail at compile time or impossible to
write. It is ready to be cut into implementation tickets.

## Notes

- Planning only: tickets resolve decisions, the compiler does not change inside this map. When no ticket is left, call
  `to-spec` on the map.
- Skills for every session: `grilling` and `domain-modeling`; `prototype` for the prototype tickets. Terms live in
  `CONTEXT.md`.
- Talk to the user in Russian, write artifacts in English, plain ASCII.
- Evidence of real mistakes: the mod repos `_sandbox` and `_sandbox-r56` in
  `C:\Users\evgeny\Documents\Paradox Interactive\Hearts of Iron IV\mod\`. The user sometimes parks the sources beside
  them as `_hidden` and `_hidden-r56`. Tickets are in `.scratch/*/issues/`, checks in `.scratch/scripts/check_*.py`.
  "Mod ticket NN" below means `scenario-engine-regressions/issues/NN-*.md` in `_sandbox`.
- HSL code will be written mostly by Sonnet 5.6 at low effort. A form, a message or a line of the guide has to work for that
  model, and trials run on it.
- The specification made from this map is [spec.md](spec.md). Every ticket is resolved.
- Research reports live on local branches `research/<name>` of this repo. They are never merged and never pushed.

Settled with the user while charting (2026-12-30):

- Scope of the effort: the language, the compiler, static checks, error messages and a language reference for agents.
- Breaking changes are allowed when old code fails with a clear error instead of changing its meaning silently, and
  when a script can move both mods to the new form.
- Suspicious code is an error and fails the build. There is no mark for exceptions, see "Marking deliberate exceptions".
- Acceptance: the new HSL rejects, or makes impossible to write, every mistake in the catalogue of real mistakes.
- Ceiling of strictness: the compiler knows the whole project (names, the scope of every block, declared variables).
  No full type system.
- `.include` payloads are checked as strictly as `.hsl`, but only our lines and not the vanilla text around them. The
  starting scope comes from the place of insertion.
- Only language-level checks move into HSL. Design checks stay in the mods.

## Decisions so far

<!-- the index: one line per closed ticket -->

- [What the engine documentation can prove](issues/02-what-the-engine-documentation-can-prove.md): the game documents names
  and calling scopes; the CWTools rules add target scopes, comparisons and starting scopes; the scope of a scripted
  effect is in no source.
- [Ready-made validators](issues/03-ready-made-validators.md): no tool fits as a build step; the CWTools rules (MIT) are
  a strong source of names, scopes and types; HSL must find a country compared with itself on its own.
- [What helps LLMs write correct code](issues/04-what-helps-llms-write-correct-code.md): checks catch wrong names and not
  wrong logic; errors should list the valid alternatives; examples and one targeted rule help, always-loaded files do
  not clearly help.
- [Catalogue of real mistakes](issues/01-catalogue-of-real-mistakes.md): 24 cases, 22 of them compile today; scope
  mistakes dominate and are silent in the game, typos and a forgotten `&` are rare on record.
- [Scope model](issues/05-scope-model.md): objects are named with `as`, `for` and `self`; `THIS` and `PREV` leave the
  source; a scripted effect lists the `ROOT`, `FROM` or caller's object it needs in its header; a name has one home.
- [Variable rules](issues/06-variable-rules.md): persistent variables are declared with owner and kind, and a write keeps
  `&`; a temp is private to its definition; scripted effects get parameters and results; unset reads, unread variables
  and bare words are errors; enums replace magic numbers.
- [Project index](issues/07-project-index.md): every build knows the game, the base mods and the whole project, set in
  `hsl.toml`; an unknown name is an error; a build with an error writes nothing; no game means no full build.
- [Comparisons](issues/08-comparisons.md): one set of operators, and the compiler picks the form of the game; objects are
  compared with `==`; an object related to itself, `null` for a variable and `is_ai == true` are errors.
- [File structure rules](issues/09-file-structure-rules.md): a table says what each folder and block may hold, and
  `.include` payloads obey it where they land; a single field or a definition written twice is an error; an address must
  name one block, with a count (`else_if[5 of 6]`).
- [Error messages](issues/10-error-messages.md): a short block with the right line of our source, a code in words, and
  either the one right correction or the alternatives; all errors in one run, 20 in full; the last line is the verdict.
- [Reference for agents](issues/13-reference-for-agents.md): one guide of at most 300 lines, printed by `--guide` and named in
  the rule that both mods share; `--find` answers questions about names, `--explain` about errors; tests keep it true.
- [Whether to measure with an LLM](issues/14-measure-with-an-llm.md): old and new are not compared, the catalogue is the
  proof; Sonnet 5.6 at low effort tries the syntax before the specification and again with the real compiler.
- [Checks through macros](issues/15-checks-through-macros.md): the body is checked once and every call after substitution; the
  body shows what a parameter expects; a call shows a write with `&`; only `{_x_}` is replaced in text; arguments can be
  passed by name.
- [Engine quirks](issues/16-engine-quirks.md): two of the three cases were follow-on errors and need no rule; an argument that
  wants an object takes a variable, and the compiler finds the form; HSL keeps one list of corrections, each with a proof.
- [Marking deliberate exceptions](issues/11-marking-exceptions.md): there is no mark; a flag that nobody sets is declared in
  `flags external:` with a reason; `raw` leaves the language; a line that does nothing is an error.
- [Trial of the new syntax](issues/17-trial-of-the-new-syntax.md): Sonnet 5.6 at low effort can write it from the guide; inside
  a block with a name every effect says whose it is; a temp array starts empty; the draft of the guide is there.
- [Migration of the mods](issues/12-migration-of-the-mods.md): the core and both mods switch once, by a script that starts from
  the current sources; the compiler grows on `next` in eight steps, each tried on copies of the mods; the `.txt` may differ
  only in five named ways.

## Not yet specified

Nothing at the moment.

## Out of scope

- Checks in the running game (`error.log` analysis, observer runs): the `playtest-hoi4` skill covers them.
- Design checks of the mods (arcs, Honor, rivals) and a plugin mechanism for them: they stay in `check_*.py`.
- A full type system: too much for the mistakes seen so far.
- The implementation itself: it starts from the specification, as a separate effort.
