# 14 - Whether to measure with an LLM

Label: wayfinder:grilling
Type: grilling
Status: resolved
Blocked by: 01, 04

## Question

Do we also measure the error rate of an LLM on the same tasks with the old and the new HSL, or is the catalogue of real
mistakes enough? If we measure: which tasks, which models, how many runs, how a result is judged without the game, and
which result would change a decision of this map.

From "Reference for agents": the guide is part of the new HSL, so a comparison of old and new also compares the ReadMe with
the guide. Decide whether that is wanted. The limit of 300 lines is a guess that a measurement could test.

## Answer

Settled with the user on 2026-12-30 in one round. The old and the new HSL are not compared. A small trial shows whether
the model that will write the code can use the new syntax, once before the specification and once after the
implementation.

1. **No comparison of old and new.** The catalogue is the proof: the new HSL rejects every case or makes it impossible to
   write, and ordinary tests check that. A percentage would change no decision of this map. It would take about 2,000
   sessions, and a difference below about 10 points would not show. The new compiler does not exist yet either.
2. **A trial before the specification**, as a ticket of its own: [Trial of the new syntax](17-trial-of-the-new-syntax.md).
   The model gets a draft of the guide and a task, and answers with code. No compiler is needed. It runs when the whole
   syntax is decided, and "Migration of the mods" waits for it. The draft becomes the start of `guide.md`.
3. **The model is Sonnet 5.6 at low effort, and only that one.** The user will write HSL mostly with it. The proposal to test
   Opus 5.6 as well was dropped: a form that only a stronger model gets right does not help.
4. **Two parts, 90 short answers**: 12 tasks that ask for code and 6 mistakes with their new error message to correct,
   5 runs each.
5. **Judging without the game and the compiler.** The right answer and the list of what counts as a mistake are written
   before the first run. A script finds the simple ones, the agent reads the rest and quotes the line for each.
   A silent mistake, which the new compiler would let through, is discussed even when it happens once. A mistake that
   the compiler would catch is discussed when it happens in 2 of the 5 runs of one task. The user decides each time:
   another form, an error of its own, a line in the guide, or nothing.
6. **The limit of 300 lines and the ReadMe are not measured.** If the draft is not enough, it gets a line against the
   mistake that was made. The ReadMe describes the old language, so a comparison with it says nothing.
7. **After the implementation, as part of the specification:**
   - The 12 tasks run once more before the mods are migrated, on the same model, now with the real compiler, `--guide`,
     `--find` and `--explain`. The result: does the agent reach the right code, after how many builds, and which
     mistakes did nothing report.
   - From then on real work is the measure. When a bug of a mod is caused by the language, its minimal example goes into the
     catalogue and the tests of HSL together with the fix. There is no permanent counter of errors.

Facts behind the decisions:

- The numbers of point 1 come from the report of "What helps LLMs write correct code", section 7.
- An invented language that resembles C/JavaScript loses many answers to constructs that are usual elsewhere and forbidden
  there. The new HSL resembles Python and has its own `self`, `&`, `vars`, `_` and rule for arguments after an arrow.
- So far HSL was written by stronger models. Of the 324 commits of `_sandbox` that touch `.hsl`, `.hml` or `.include`, 122 name
  Opus 5.6 as co-author, 50 Opus 5.5, 3 Sonnet 5.5 and 1 Haiku 5.5. So the catalogue holds mistakes of stronger models,
  and Sonnet at low effort may make others.
