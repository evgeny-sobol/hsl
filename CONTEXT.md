# HSL

A Python-like language that compiles to Hearts of Iron IV script. This file fixes the words used for the language and
its mistakes.

## Language

**Scope**:
The game object (country, state, character) that a block of script works on.
_Avoid_: Context, namespace

**Loop variable**:
The name that a scope loop gives to the object of each pass, such as `x` in `for x in every_country()`.
_Avoid_: Alias, iterator

**Object name**:
A name that means one game object for a whole block, however deep the code goes. `self`, a loop variable and a name given
with `as` are object names.
_Avoid_: Pointer, alias

**Self**:
The object on which a definition, or a block started by the game, began. Written `self`. It is not the current scope.
_Avoid_: THIS, current country

**Hop**:
A change of scope from one object to another, by a block, a loop or an arrow.
_Avoid_: Jump, scope switch

**Caller's object**:
The object that was in scope just before a scripted effect or trigger was called on another one.
_Avoid_: PREV, second parameter

**Persistent variable**:
A declared variable that the game keeps on its owner between runs of the script. A write to it is marked with `&`.
_Avoid_: Global variable, saved variable

**Owner**:
What a persistent variable is stored on: a country, a state, or the whole game (`global`).
_Avoid_: Home, scope of a variable

**Temp variable**:
A variable without `&`. It belongs to one definition or macro and is gone when that ends.
_Avoid_: Local variable

**Chain variable**:
A temp variable that is declared as shared by a whole chain of effects.
_Avoid_: Shared temp, implicit parameter

**Kind**:
What a value stands for: a number, a country, a state, a token or a word of one enum.
_Avoid_: Type

**Enum**:
A declared list of words that stand for fixed numbers, for a variable that holds one of them.
_Avoid_: Constant, word literal

**Parameter**:
A value that a scripted effect or a macro receives by name from the code that calls it.
_Avoid_: Argument (that is the value in the call), incoming temp

**Result**:
A value that a scripted effect gives back to the code that calls it.
_Avoid_: Return value, outgoing temp

**Macro**:
A named piece of source that the compiler puts in place of each call. Nothing of it is left in the game.
_Avoid_: Function, template

**Body**:
The lines of a macro, before any argument is put into them.
_Avoid_: Definition, template

**Expansion**:
What one call of a macro turns into once its arguments are in place.
_Avoid_: Instance, inlining

**Project**:
The sources of one mod, with the files written by hand beside them. Generated files are not part of it.
_Avoid_: Mod folder, workspace

**Base mod**:
A mod that the project is built on top of, such as Road to 56.
_Avoid_: Parent mod, vanilla

**Layer**:
One of the sets of files that the game loads over each other: the game, each base mod, the project. A higher layer
replaces files of a lower one.
_Avoid_: Root, vanilla root

**Project index**:
All names that exist for a project, from all its layers, with the place where each is defined.
_Avoid_: Symbol table, database

**Container**:
A block that may stand in many files, because the game merges its contents, such as `ideas` or `on_actions`.
_Avoid_: Wrapper, root block

**Field**:
A named entry that a block expects, such as `available` in a focus. A block allows it once or any number of times.
_Avoid_: Key, property

**Payload**:
The lines that an `.include` puts into a file of a lower layer.
_Avoid_: Splice, injection, patch

**Address**:
The path of block names in an `.include` that leads to one block of a file of a lower layer.
_Avoid_: Selector (that is one part of it, in square brackets), navigation

**Correction**:
An entry kept by HSL, with its proof, that overrides what the outside sources say about a word of the game.
_Avoid_: Override, patch

**External flag**:
A flag that the project reads and never sets, declared with the reason.
_Avoid_: Exception, suppressed flag

**Quirk**:
Behaviour of the game that its documentation and the outside sources do not tell or get wrong.
_Avoid_: Engine bug, limitation

**Follow-on error**:
An error that the game reports only because of an earlier error in the same file.
_Avoid_: Cascade, secondary error

**Error code**:
The fixed words that name one kind of mistake, such as `unknown-name`.
_Avoid_: Error number, rule id

**Guide**:
The one document about HSL that an agent reads whole before its first change.
_Avoid_: Reference, manual

**Silent mistake**:
Wrong source that compiles without an error and fails or misbehaves only in the game.
_Avoid_: Runtime error, warning

**Switch**:
The one session in which the shared core and both mods move from the old HSL to the new one.
_Avoid_: Migration (that is the whole work), rollout

**Language-level check**:
A check that needs only the rules of HSL and of the game, and would be right for any mod.
_Avoid_: Lint

**Design check**:
A check that needs the design of one mod, such as its arcs or its Honor system. It belongs to that mod.
_Avoid_: Project lint
