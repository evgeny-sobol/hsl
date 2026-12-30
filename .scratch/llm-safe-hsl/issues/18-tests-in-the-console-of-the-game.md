# 18 - Tests in the console of the game

Status: ready-for-agent
Type: task
Blocked by: none

## What to build

Six facts about the game decide how later tickets compile. Each gets an answer with a proof from the running game: the
input, the output of the console or the line of `game.log`, and the version of the game.

1. A temp survives a hop and a call of a scripted effect, in both directions. Parameters and results stand on this.
2. Which of two `ai_will_do`, and which of two `completion_reward`, in one focus the game reads.
3. What `PREV` means inside `PREV:`.
4. Whether `=` of a trigger with a number means "equal" or "at least".
5. What an assignment to a temp does inside `OR:` and `NOT:` of a trigger.
6. Whether math with `clamp` works in `common/on_actions` in a file without other errors.

The agent prepares a small probe that does not touch the mods and the exact lines for the console; the user starts the
game and types them (`eval_effect`, `eval_trigger`). The user decides when.

## Acceptance criteria

- [ ] All six questions have an answer with its proof under `## Answer` in this ticket.
- [ ] An answer that contradicts the specification is shown to the user before any ticket that depends on it starts;
      if the first test fails, parameters and results are decided again.
- [ ] The probe is removed and the mods are unchanged.

## Sources

- Specification: [spec.md](../spec.md), "Tests in the console".
- Decisions and facts: [Variable rules](06-variable-rules.md), [File structure rules](09-file-structure-rules.md),
  [Engine quirks](16-engine-quirks.md), [Trial of the new syntax](17-trial-of-the-new-syntax.md).
