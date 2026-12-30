# 47 - `--find` answers questions about names

Status: ready-for-agent
Type: task
Blocked by: 26, 46

## What to build

`compiler.py <mod> --find has_opinion honor` says for each name what it is, on which object it works, its arguments in
the form of HSL and where it is defined. It knows triggers, effects, own effects with parameters and results, macros,
variables with owner and kind, fields of blocks, and ids. An unknown name lists similar ones.

Waits for: "Unknown ids are errors"; "The body of a macro and its calls".

## Acceptance criteria

- [ ] The three samples of "Reference for agents" come out as shown there.
- [ ] An argument that no source describes is shown as unknown.
- [ ] It works while the sources have errors, and writes nothing.
- [ ] The exit code is 0, also for an unknown name.
- [ ] An answer takes about as long as reading the project, not as a full build.

## Sources

- Specification: [spec.md](../spec.md), "Guide, reference and questions".
- Decisions and facts: [Reference for agents](13-reference-for-agents.md).
