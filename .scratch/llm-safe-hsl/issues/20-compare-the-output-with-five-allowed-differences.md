# 20 - Compare the output with five allowed differences

Status: ready-for-agent
Type: task
Blocked by: 19

## What to build

The comparison reads the old and the new output as trees instead of bytes. It accepts exactly five differences and
names each one it found, with a count:

- other names of temps, one to one inside a definition;
- assignments of parameters and results at calls;
- a temp array that is emptied at the start of a definition;
- a comparison of two numbers that is gone;
- merged blocks.

Everything else fails and shows the file, the path of blocks and both sides. A caller says which of the five it
expects, so that a ticket that should not rename temps fails when it does.

Waits for: "The branch `next` and a build of copies of the mods".

## Acceptance criteria

- [ ] For each of the five there is a pair of folders that passes and a pair that is almost the same and fails, for
      example two old temps that got one new name, or a merged block that lost a line.
- [ ] A difference that is allowed but was not expected by the caller fails.
- [ ] A missing, an extra and a reordered file or block fail.
- [ ] Comparing the full output of both mods takes about a minute at most.

## Sources

- Specification: [spec.md](../spec.md), "Moving the mods", "Testing Decisions".
- Decisions and facts: [Migration of the mods](12-migration-of-the-mods.md).
