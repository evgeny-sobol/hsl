# 03 - Ready-made validators

Label: wayfinder:research
Type: research
Status: resolved
Blocked by: none

## Question

Can an existing HoI4 script validator (CWTools, hoi4-tiger or another) do part of the checking, run on the compiled
`.txt` or used as a source of rules? Compare: what each one checks, how current it is with the game, licence, how it
runs without an editor, how it handles a mod on top of Rt56, and whether its findings can be mapped back to HSL lines.

Report: branch `research/validators`.

## Answer

No validator can be the checker of HSL as it stands, but the CWTools rules for HoI4 are a strong source of rules.

- **CWTools rules** (MIT, plain text files): names, supported scopes, the scope a block leads to, argument types, and
  typed references to events, ideas and focuses. They were last updated for 1.19.3, yet they cover 585 of 601 triggers
  and 551 of 554 effects that the documentation of the installed game 1.20.2.1 lists (names only, measured).
- **hoi4-tiger**: pinned to game 1.16.4, its own ReadMe promises "thousands of false positives", and GPL-3.0 keeps its
  tables out of HSL. Rejected.
- **hoi4-agent-tools** (Apache-2.0): an MCP server that reads the documentation of the installed game. The most current
  of the three. Not a command line tool, so it cannot be a build step; useful as an example of the approach.
- Running a tool on the compiled `.txt` needs a map from output lines to HSL lines, which the compiler does not have.
- By the code, none of the three reports a country compared with itself (mod tickets 61, 63, 77) or a trigger inside
  `check_variable`; for hoi4-tiger and hoi4-agent-tools part of this is "unknown". HSL has to do these checks itself.

Nothing was installed or run, so the answers come from source code. Whether HSL uses the CWTools rules, the
documentation of the game or both is decided in "Project index".

Report: branch `research/validators`, `.scratch/llm-safe-hsl/research/03-validators.md`.
