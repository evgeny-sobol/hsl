# 49 - The guide and the whole catalogue

Status: ready-for-agent
Type: task
Blocked by: 27, 29, 30, 34, 39, 43, 46, 47

## What to build

`guide.md` starts from the draft of the trial, says nothing that the compiler does not do, and has at most 300 lines.
`--guide` prints it without a mod and without the game. `ReadMe.md` is for people: what HSL is, how to install and run
it, how to move from 0.1, and a link to the guide. The demo is rewritten in the new language and stays as a test. The
Notepad++ language file knows the new words.

All 24 cases of the catalogue run as tests. The ones that must fail give their code from the table of the
specification, the five that became legal compile to the right script.

Waits for: "A flag that nobody sets"; "`else` without `if`, and double definitions"; "An address names one block, and
a single field stands once"; "An effect in a named block says whose it is"; "Reads without a write, and writes without
a read"; "A variable in an argument"; "The body of a macro and its calls"; "`--find` answers questions about names".

## Acceptance criteria

- [ ] Every example of the guide is built by a test and compared with its expected result; a wrong line in it is
      marked and gives its error.
- [ ] The guide has the traps of "Reference for agents" and the four of "Engine quirks".
- [ ] All 24 cases pass, and a case fails when it is rejected for another reason.
- [ ] Every code of the specification has an entry and a test; a code that turned out to be needless is removed from
      the specification with a note.
- [ ] `ReadMe.md` does not describe the language a second time.

## Sources

- Specification: [spec.md](../spec.md), "Guide, reference and questions", "Error codes", "Testing Decisions".
- Decisions and facts: [Catalogue of real mistakes](01-catalogue-of-real-mistakes.md),
  [Reference for agents](13-reference-for-agents.md), [Trial of the new syntax](17-trial-of-the-new-syntax.md).
