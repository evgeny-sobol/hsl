# 51 - The generators of the core write the new language

Status: ready-for-agent
Type: task
Blocked by: 49

## What to build

The builder of the arcs and the tools that write hooks and engine files produce the new language by themselves. The
proof is the output: the new sources build into the same script as the old generated sources after the conversion. The
tests of the builder read conditions in the new form.

The work stays off the branch that the mods use until the switch.

Waits for: "The guide and the whole catalogue".

## Acceptance criteria

- [ ] For all 19 and 23 arc descriptions the script built from the new generator equals the one from the converted old
      output.
- [ ] The generated sources have enum words, parameters and names, and no old form.
- [ ] The tests of the builder pass.
- [ ] The arc descriptions themselves did not change.

## Sources

- Specification: [spec.md](../spec.md), "Moving the mods".
- Decisions and facts: [Migration of the mods](12-migration-of-the-mods.md).
