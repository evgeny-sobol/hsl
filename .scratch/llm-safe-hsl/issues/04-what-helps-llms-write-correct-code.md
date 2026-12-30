# 04 - What helps LLMs write correct code

Label: wayfinder:research
Type: research
Status: resolved
Blocked by: none

## Question

What is known from primary sources about language and compiler features that lower the error rate of LLMs, above all in
languages that are rare in training data? Cover static checks and types, the content and format of error messages,
similarity to a known language (HSL looks like Python and differs from it), a language reference in the context, and
how such an effect is measured.

Report: branch `research/llm-languages`.

## Answer

The evidence supports the direction of this map, but not every detail of it. Most numbers come from small or older
models, and none from a 2026 agent on a rare language with a semantic checker.

- **Checks**: static checkers find invented names and attributes well and miss wrong logic and data flow. In TLA+ the
  best models pass nearly every syntax check and only about a quarter of the semantic checks, which is the situation of
  HSL today.
- **Error messages**: one controlled study, in a text game and not in code: listing the valid alternatives adds about
  40 points of success, location alone adds little, and JSON against prose makes no difference. Nothing is measured for
  one error against all errors at once.
- **Similarity to Python**: habits of known languages leak into rare ones. In an invented language that resembles
  C/JavaScript the best model solves 58% against 87.5% in Python, and a construct that is forbidden there but usual
  elsewhere is a large share of the failures.
- **Reference**: short examples and one rule aimed at the most frequent mistake help about equally (16.5% -> 40.3% and
  37.4%), together more (58.0%). Files that are always in the context gave no clear gain and cost about 20% more.
- **Measurement**: both variants need the same number of attempts. With 100 tasks and 10 runs each, a difference below
  about 10 points is not detectable; that is 2,000 sessions.
- **No evidence** on: explicit against implicit syntax, the size of a reference, pairs of wrong and right code.

Report: branch `research/llm-languages`, `.scratch/llm-safe-hsl/research/04-llm-languages.md`. Its section 5.3 is
corrected by the review at its end.
