# 07 - Project index

Label: wayfinder:grilling
Type: grilling
Status: resolved
Blocked by: 02, 03

## Question

Where does the compiler get the set of known names, and what does it do with a name it does not know? Decide the
sources (engine documentation, vanilla scripts, the mod, Rt56, macros), how several roots override each other, whether
the game path becomes mandatory for a build, which names are checked (triggers, effects, events, ideas, focuses, flags,
states, tags), whether an existing validator is part of the answer, and the behaviour when the game is not installed.

"Scope model" needs from the index: the blocks that change scope and the kind of object they lead to, the kinds each
trigger and effect supports, which hooks and files set `ROOT` and `FROM`, and who calls each scripted effect.

"Variable rules" needs from the index: the variables of the game and of the base mod, the temps that its scripted effects
use, every read of a variable in `.yml` and interface files, and one declaration per name across the project. A shared
core and two mods see the same declarations.

## Answer

Settled with the user on 2026-12-30 in two rounds. Every build knows the whole project, the base mods and the game. A
name with a place of definition must exist there, and a build with an error writes nothing.

```toml
# hsl.toml, at the root of the mod _sandbox-r56
game = "C:/Games/Steam/steamapps/common/Hearts of Iron IV"
base = ["C:/Games/Steam/steamapps/workshop/content/394360/820260968"]   # Rt56; empty for _sandbox
```

1. **Sources**, each with one role:
   - the documentation of the installed game: which triggers, effects and engine variables exist;
   - a table made from the CWTools rules and kept in this repo with its MIT notice: calling scopes, where a block
     leads, the kinds of arguments, which hooks set `ROOT` and `FROM`;
   - a short list of corrections of HSL, which wins over the table. Structure words that the documentation does not list
     (`limit`, `else_if`, `capital_scope`, `faction_leader`) belong there;
   - the scripts of the game, the base mods and the project: all other names.

   Ready-made validators are not a build step.
2. **Layers**: the game, then the base mods in order, then the project. As in the game, a file replaces the file with the
   same path in a lower layer, and `replace_path` of a descriptor hides a whole folder. An `.include` takes its source
   from the topmost layer below the project that has the file, so `romania_ttbe.include` needs no hand-made copy.
3. **Configuration** is `hsl.toml` at the root of the mod. The command becomes `compiler.py <mod>`; arguments can
   override the paths on another computer.
4. **Without the game** the build is an error. `--without-game` asks for a partial build: it runs only the checks that need
   nothing but the project, does not build `.include` files, and says at the end what was not checked.
5. **Names that are checked**: triggers, effects, scripted effects and triggers; events, focuses, decisions, missions,
   ideas, technologies, characters, ideologies, opinion modifiers, dynamic modifiers, tags with their aliases, and states;
   flags and `event_target`, which may be read only if something sets them; localisation keys, by the English files. An
   unknown name is an error that lists similar names. An argument whose kind of name the table does not know is not
   checked. Closes cases n1 and n2.
6. **Built names.** A name with a macro parameter is checked after substitution. Of `flag@FROM` the part before `@` is
   checked. A name that the game builds while it runs (`[?x]` inside `meta_effect`) is not checked.
7. **Shared code gets no conditions on names.** `if known(...)` was rejected: a typo in it would silently drop code. An id
   that differs between two mods comes from a definition or a macro of each mod, as now. A read of a flag that nobody
   sets in one of them is declared in `flags external:` ("Marking deliberate exceptions").
8. **A game patch.** Names come from the installed game. A new trigger works at once, without checks of scope and
   arguments; an unknown block counts as in point 6 of "Scope model". A name that is gone from the documentation and is
   not in the corrections is an error. If the game is newer than the version the table was checked with, the build prints
   one line and goes on. A separate command compares the table with the installed game and lists what to add.
9. **Every run reads and checks the whole project**, because a rename in one file can break another that did not change.
   Only a `.txt` whose content changes is written. The index of the game and the base mods is cached in a user folder, not
   in the mod, so it never reaches the Workshop; an entry is out of date when the size or the date of its file changes.
   `watcher.py` works in the same way.
10. **All or nothing.** With any error, no `.txt` changes. Today the good files are written and the broken one stays old,
    so the game would load a mix of two versions.
11. **A name that a lower layer already defines** in another file is an error with the path of that definition. To
    override it on purpose, use an `.include` or a file with the same path. `on_actions` and other places that the game
    merges are exempt. Duplicates inside the project belong to "File structure rules".
12. **The project layer** is `.hsl`, `.hml` and `.include`, plus the `.txt`, `.yml` and interface files written by hand,
    which are read for names and for reads of variables. A generated `.txt` is never read, or the index would find names
    that are gone from the sources. Nested repositories (`core/`) are skipped, as now.

Facts behind the decisions, measured with a prototype of the index:

- Four processes index the game (4421 files, 81 MB) in 4.5 s and Rt56 (4424 files, 77 MB) in 3.1 s. Loading the cache
  takes about 0.04 s, and the stat of all files 0.06 s. The English localisation, 132,809 keys, takes 2.8 s more.
- All 82 `.hsl` files of `_sandbox` are parsed and transformed in 3.8 s with the grammar and the macros. The time for the
  `.include` files was not measured.
- About 10,200 references in `_sandbox` were looked up, 3735 of them tags and 4159 global flags. Only four country flags
  are unknown: `expelled_by_leader`, which nobody sets (the GDD page "Honor System" says so), `sandbox_ends_pact_group`,
  which only `_sandbox-r56` sets, and `SPR_sent_volunteers_to_SPA_flag` and `debug_force_songsuradet_cw` of the game
  itself.
- `_sandbox-r56` has two more, `EST_vapsid_takeover` and `JAP_AI_RANDOM_COMMUNIST_2`: the file of the game that sets them
  is replaced by Rt56. Without the game below Rt56, 259 tags with 5686 uses would be unknown.
- No name defined in our `.hsl` files equals one in another file of a lower layer, except hooks in `on_actions`.
- All 485 `.include` files of `_sandbox-r56` have a source in Rt56.
- The game is version 1.20.2.1, the CWTools rules are for 1.19.3. They miss 16 of 601 documented triggers (11 are
  `career_profile...`) and 3 of 554 effects.
- `has_government = SWE` is legitimate: the argument may be an ideology or a tag.
