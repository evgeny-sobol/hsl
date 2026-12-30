# 22 - Reading and writing are separate stages

Status: ready-for-agent
Type: task
Blocked by: 21

## What to build

A preparation without a new feature. Today one pass turns the parse tree directly into output nodes that have no
positions, one file at a time, and macros are replaced on the way. After this ticket all sources of the project are
first read into trees that keep the file, line and column of every name, also after line continuations, inside a
payload and through a macro. Macros are replaced in these trees, and a node that came from a macro knows its call and
its line in the body. A last stage writes the script.

There is a place between reading and writing where later tickets bind names and check them. The order of files does
not matter any more for macros, but names made by the compiler keep their numbering, because the output must not
change.

Waits for: "`hsl.toml`, all or nothing, and the verdict".

## Acceptance criteria

- [ ] Both mods and the demo give the same output as before, byte for byte.
- [ ] For a test project, the tree gives the right line and column of a name after two line continuations, in line 2
      of a payload that stands deep in an `.include`, and in a macro called by a macro.
- [ ] A build of either mod takes no longer than the full build of today (16 s and 24 s on this machine).
- [ ] All old tests pass; those that called inner functions go through the command now.

## Sources

- Specification: [spec.md](../spec.md), "Structure of the compiler".
- Decisions and facts: [Error messages](10-error-messages.md).
