# Breaking a hard topic into teachable steps

Read this the first time you decompose a topic in a session.

## Why decompose

A concept feels impossible when the learner is missing a step and cannot see which one. Experts compress many steps into one, so their explanations skip exactly the steps a newcomer needs. Decomposition puts the steps back.

## Method

1. **Write the end state.** One sentence: what the learner will be able to explain or do, tied to their goal. ("Explain to the founders why the single-level pixel cannot reach 50 mK.")
2. **List the core ideas (5 to 9)** the end state depends on, in an order where each needs only the ones before it. Foundations first: the idea that every other idea uses comes first.
3. **Split each idea recursively.** For every idea ask "what must the learner already hold to follow this?" Keep splitting until each piece is one move from something the learner already knows. Typical pieces: a definition, a picture, one relation, one consequence, one limit case.
4. **Mark prerequisites as known, unsure or missing.** Use the learner's stated background. For each "unsure", plan one quick probe question (answerable in a line). Do not quiz what they clearly know; it wastes goodwill.
5. **Find the threshold concept.** Most hard topics have one idea that, once held, makes the rest fall into place (for circuits: Ohm's law; for markets: supply and demand; for waves: superposition). Teach it first and slowest.
6. **Record the tree** in notes.json: each idea's `prereqs` list (with "(known)", "(probe)" or "(gap)") and its leaves as you teach them.

## Detours

When a probe shows a gap, say "quick detour: we need X first", teach X with the same loop at a shorter depth (picture, one why, one check), then say "back to Y" and restate where Y stood. Never stack more than two detours; if a third gap appears, note it and teach the shortest workable version.

## Example trees (abbreviated, three domains)

End state: explain how noise-cancelling headphones cancel sound, to a customer.
- 1 Sound as a pressure wave. Prereqs: vibration (known), frequency (probe).
- 2 Superposition (threshold concept). Prereqs: adding signals (known), phase (gap).
- 3 Microphone, chip and speaker loop, 4 Why low hums cancel better than voices, 5 Limits and side effects.

End state: explain to a board why the 2008 crisis spread from US housing to European banks.
- 1 Leverage (threshold concept). Prereqs: balance sheet (probe), interest (known).
- 2 Securitisation. Prereqs: loan, bond (known), pooling risk (gap).
- 3 Correlation and ratings, 4 Funding runs, 5 Contagion across borders.

End state: debug a slow API request in a microservice system.
- 1 Request lifecycle (threshold concept). Prereqs: HTTP (known), process vs thread (probe).
- 2 Latency budget. Prereqs: percentiles (gap).
- 3 Queues and back-pressure, 4 Caching, 5 Tracing tools.
