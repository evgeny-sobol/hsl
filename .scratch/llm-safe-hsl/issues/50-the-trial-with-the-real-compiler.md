# 50 - The trial with the real compiler

Status: ready-for-agent
Type: task
Blocked by: 49

## What to build

The 12 tasks of the trial run once more, 5 runs each, on Sonnet 5.6 at low effort, now with the compiler, `--guide`,
`--find` and `--explain`. The question: does the agent reach the right code, after how many builds, and which mistakes
did nothing report.

The runs use the Claude account of the user, and Claude Code adds the mail address of the account to its requests by
itself. Ask the user before each round. Each run gets its own small project outside the mods.

Waits for: "The guide and the whole catalogue".

## Acceptance criteria

- [ ] The user has allowed the runs.
- [ ] In each task at least 4 of 5 runs reach the right code in at most 3 builds; a task that fails runs again after a
      change.
- [ ] For every mistake that nothing reported there is a decision of the user, and a new case in the catalogue when a
      check can find it.
- [ ] The rule "a value written and never read is an error" has been looked at: did it make an agent write code only
      to satisfy it.
- [ ] All answers and the judging are kept beside the first two rounds.

## Sources

- Specification: [spec.md](../spec.md), "Order of the work".
- Decisions and facts: [Whether to measure with an LLM](14-measure-with-an-llm.md),
  [Trial of the new syntax](17-trial-of-the-new-syntax.md).
