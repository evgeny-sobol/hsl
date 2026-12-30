# 13 - Reference for agents

Label: wayfinder:grilling
Type: grilling
Status: resolved
Blocked by: 04, 05, 06, 08

## Question

What does an agent read before it writes HSL, and how does it get there? Decide the form (a short rules file, a skill,
a reference with examples of wrong and right code, output of the compiler), the size, who keeps it equal to the
compiler, and how it reaches agents that work in the mod repos and not in this one.

From "Variable rules": the declarations are a list of all the persistent state of a mod with owner and kind. Decide
whether an agent reads it, and in which form.

From "Project index": the compiler knows every name with the scopes and arguments that go with it. Decide whether agents
get a command that answers "does this name exist" and "how is this trigger called".

From "Comparisons": the reference says that `every_country()` and `any_country` include the country itself (write
`c != self`), and that `tag` and `original_tag` differ for the sides of a civil war.

From "File structure rules": the reference shows the three headers of an `.include` (`x:` adds to a block, `+x:` creates one,
`-x:` removes one) and the address with a count, because `+x:` for an existing block is the most common mistake.

From "Error messages": the codes (`missing-colon`, `prev-in-source`) are fixed words, so the reference can use them as headings.
Decide whether it does, and whether the compiler prints such an entry on request.

## Answer

Settled with the user on 2026-12-30 in one round. An agent reads one short guide before its first change, and asks the
compiler for everything that the compiler knows.

```
compiler.py --guide                     # the whole guide
compiler.py --explain prev-in-source    # one entry about an error
compiler.py <mod> --find has_opinion honor has_opinon

has_opinion: trigger, on a country
  has_opinion:
    target(<country>)
    value > <number>
honor: variable of a country, number (common/sandbox_vars.hsl:12)
has_opinon: unknown, similar: has_opinion
```

1. **One guide**, `guide.md` in this repo, written for agents, read whole, at most 300 lines. `ReadMe.md` stays for people
   (what HSL is, installation, running) and links to the guide instead of describing the language. `demo.hsl` stays as a
   test only.
2. **Contents**: only what an agent cannot guess from Python and does not learn from an error. In this order:
   - the main rule: objects have names (`as`, `for`, `self`), and `THIS` and `PREV` are not written;
   - variables, parameters and results, comparisons;
   - `.include`: the three headers (`x:` adds to a block, `+x:` creates one, `-x:` removes one) and the address with a
     count;
   - differences from Python;
   - traps that the compiler does not see: `every_country()` and `any_country` may return the country itself (write
     `c != self`), and `tag` and `original_tag` differ for the sides of a civil war.

   "Engine quirks", point 8, adds four traps to the last item.

   Every section has a short example of new code. There are no lists of triggers or other names.
3. **The way to it.** `--guide` prints the guide, so it always belongs to the compiler in use. The rule
   `.agents/rules/compile-after-hsl.md` of the shared core gets one more sentence: before the first change of an `.hsl`,
   `.hml` or `.include` file read `--guide`, after the changes build. The sync of the core already brings this rule to both
   mods, and it works for every agent and not only for Claude. No skill.
4. **`--find`** answers from the project index: what a name is, on which object it works, its arguments in the form of HSL,
   and where it is defined. It covers triggers, effects, our effects with their parameters and results, macros,
   variables with owner and kind, fields of blocks and ids. An unknown name lists similar ones. There is no separate list
   of the variables: the `vars` blocks are that list.
5. **`--explain`** prints one entry of `errors.md`. Its headings are the error codes, and an entry has a wrong example, the
   right one and the reason. A failed build prints one line that names this command, just before the verdict. The guide
   does not repeat the entries.
6. **Tests keep both files true.** Every example of the guide is compiled and compared with the expected result. Every wrong
   example of `errors.md` must give exactly its code, and the right one must pass. A code without an entry fails the
   tests. Prose is not tested, so there should be little of it.

Details for the specification, chosen by the agent and not discussed:

- `--guide` and `--explain` need neither a mod nor the game. `--find` needs both, like a build, but works while the sources
  have errors and writes nothing.
- `--find` ends with exit code 0 also for an unknown name, because the question was answered.
- An argument that no source describes is shown as unknown and not left out.

Facts behind the decisions:

- 7 sessions in the logs of `_sandbox` changed HSL sources. 2 opened the ReadMe before the first change, 3 after 1, 9 and 11
  changes, 2 never. The late ones searched it for a word and did not read it whole. 5 of the 7 looked into the source of
  the compiler. The count of changes made through the shell is approximate.
- The rules of the mods say to build after a change. None says where the language is described.
- The two longest sessions searched the documentation of the game 58 times. For `has_opinion` it gives the scope and one
  sentence, and no arguments; the CWTools rules have `target` and `value`.
- "What helps LLMs write correct code": examples together with one targeted rule help most, files that are always in the
  context gave no clear gain. Nothing is known about the best size, so 300 lines is a guess, and nothing about pairs of
  wrong and right code.
