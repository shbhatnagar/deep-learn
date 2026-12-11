# Example sessions

Simulated 12-turn sessions: one model played the tutor following the skill, and a scripted learner persona replied. Each folder has the transcript, the notes file, the built mind map (`.excalidraw` and `mindmap.html`) and the visuals.

| Folder | Learner | What it tests |
|---|---|---|
| `stuck-learner-transformer` | Operations manager, repeats a wrong idea, often says "no idea" | Footholds, wrong-model handling, prerequisite detours |
| `impatient-learner-public-key` | CTO who pushes to skip ahead | Holding the line without stalling, calibration when nothing is given |
| `expert-learner-bayes` | Statistician learning Bayesian A/B testing, jumps ahead | Pitching at expert level, the credible vs confidence interval trap |

These ran on the first version of the skill. Each transcript ends with a friction log; the fixes it led to (pacing, mastery-gated status, the impatience and expert rules, aspect read from the SVG) are in the current `SKILL.md`. Open `mindmap.html` in a browser, or drag the `.excalidraw` file onto excalidraw.com.

`expert-learner-bayes/bayes-ab-top.svg` is the README preview: `bayes-ab.svg` with its viewBox cut just below idea 1's lane. Recut it after rebuilding that map. Each example's charts come from its `visuals/charts.py`; rerun it, then rebuild the map.
