# deep-learn: an AI tutor skill that teaches any concept from first principles

**deep-learn is an open-source Agent Skill for Claude Code, Claude.ai and other `SKILL.md` agents. It turns your AI assistant into a tutor that makes you understand, not just read.** It breaks any topic into a prerequisite tree and draws hand-drawn, Excalidraw-style diagrams. It asks "why" at least four levels deep (Socratic questioning) and has you explain the idea back in plain words (the Feynman technique). It quizzes you with active recall and keeps a visual revision mind map that updates as you learn.

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-blue.svg)](skills/deep-learn/SKILL.md)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-orange.svg)](.claude-plugin/plugin.json)
[![No dependencies](https://img.shields.io/badge/dependencies-Python%203%20stdlib-lightgrey.svg)](skills/deep-learn/scripts)

![How deep-learn teaches a topic: calibrate, decompose, map, then for each idea picture, predict, why ladder, Feynman, quiz and a mastery gate, with a mind map updated every turn](docs/how-it-works.svg)

## Install in 30 seconds

Pick one:

```bash
# Any agent that reads SKILL.md (Claude Code, Codex, Cursor and others), via the open skills CLI
npx skills add shbhatnagar/deep-learn -g
```

```bash
# Claude Code plugin
/plugin marketplace add shbhatnagar/deep-learn
/plugin install deep-learn@deep-learn
```

```bash
# Claude Code, plain clone plus link (updates with git pull)
git clone https://github.com/shbhatnagar/deep-learn.git && ./deep-learn/install.sh
```

**Claude.ai:** download `deep-learn.zip` from [Releases](https://github.com/shbhatnagar/deep-learn/releases) and upload it under Settings, Capabilities, Skills.

The diagrams and mind map need only Python 3, with no packages. You do not need Excalidraw: every visual opens in any browser, and an editable `.excalidraw` copy is saved too.

## Use it

Ask in plain words. The skill triggers on "teach me", "help me understand", "explain the theory", "quiz me" and similar requests. You get the best start with this template:

```
Teach me [topic]. Goal: [what you will use it for]. I already know: [your background].
```

Examples:
- *Teach me how a transformer steps voltage up or down. Goal: review a power-supply design next week. I already know: Ohm's law.*
- *Teach me Bayesian A/B testing. Goal: explain results to founders without p-values. I already know: t-tests and confidence intervals.*
- *Help me really understand why the 2008 crisis spread to European banks.*
- *Break down how public-key cryptography lets two strangers share a secret.*

## See it in action

From [a real example session](examples/expert-learner-bayes/transcript.md): a statistician learning Bayesian A/B testing tries to skip ahead, and the tutor catches a subtle slip before moving on.

> **Learner:** Roughly 97% of B's mass is above A's median, so the answer is "B probably wins". Can I stop the ladder there?
>
> **Tutor:** First a correction. "Above A's median" is a different event from "B beats A". P(pB > median of pA) is 0.997 (computed). The 0.9735 figure is P(pB > pA), a comparison of two random quantities. Keep them apart. [...] Question: with s = 540 and n = 10,000, where is the peak of B's posterior?

Every session leaves a record you can revise from: predictions, why-answers, explain-backs, quiz misses and the mind map.

**Who it is for:** engineers learning a new field, students who want real understanding rather than notes, founders and managers who must explain technical ideas, and anyone preparing to teach, interview or present.

## Why it works: learning science, built in

| Technique | What deep-learn does | Evidence base |
|---|---|---|
| Decomposition and prerequisites | Breaks the topic into a tree and probes each prerequisite. Gaps are taught first, as short detours | Hard topics are usually hard because of a missing step |
| Dual coding and concreteness fading | A concrete picture first, then a hand-drawn diagram or plot, then the equation or formal rule | Words plus pictures are remembered better than words alone |
| Socratic questioning (why ladder) | At least four "why" levels per idea: what happens, then mechanism, then principle, then a link to your field | Elaborative interrogation builds causal understanding |
| Prediction before explanation | You guess what happens before you see it | Errors you make yourself are the strongest learning moments |
| Feynman technique | You explain the idea in two to four plain sentences to someone who matters. Jargon and skipped steps get flagged | Explaining reveals what you do not yet understand |
| Active recall and interleaving | Quizzes on recall, then transfer to new cases, then mixing with earlier ideas | Retrieval practice beats rereading |
| Misconception probes | Questions that a plausible wrong mental model would get wrong | Wrong models have to be surfaced before they can be replaced |
| Mastery gate | An idea counts as learned only when you predict, explain, work a case, transfer it and avoid the trap | No false sense of progress |
| Spaced review | A "Resume here" box. The next session opens with retrieval questions from your misses | Spacing fixes memory |

Each turn follows strict rules: about 120 words of teaching, one new idea, every symbol defined with its unit and an example, and exactly one question at the end. The pacing adapts: experts compress, stuck learners get footholds, and impatient learners get narrower questions instead of answers.

## The visual revision mind map

Every concept, symbol, unit, diagram and mistake from the session goes onto a hand-drawn mind map, kept open beside the chat:
- blue: learned;
- orange: in progress;
- violet: prerequisites;
- red: "Watch out" traps;
- a glossary of symbols and units;
- one framed lane per idea, in learning order, with its diagrams beside it;
- a progress line and a "Resume here" box at the top, for the next session.

[![Top of a revision mind map from a Bayesian A/B testing session: progress, resume box and the first idea's lane](examples/expert-learner-bayes/bayes-ab-top.svg?v=1.1.1)](examples/expert-learner-bayes/bayes-ab.svg)

The top of the map: idea 1 of 7. [Open the full map](examples/expert-learner-bayes/bayes-ab.svg) for all seven lanes and the glossary.

Built by [`scripts/mindmap.py`](skills/deep-learn/scripts/mindmap.py). Teaching diagrams come from [`scripts/sketch.py`](skills/deep-learn/scripts/sketch.py): one small JSON spec gives a sketchy SVG plus an editable `.excalidraw` file. It supports boxes, ellipses, diamonds, labelled arrows, free text and data plots, and refuses to save overlapping elements. The strokes come from a Python port of [rough.js](https://github.com/rough-stuff/rough), the library Excalidraw draws with, run with Excalidraw's own settings (corner radius, roughness, dash pattern, arrowheads). Text uses Excalidraw's own handwriting font, Excalifont (SIL Open Font License), bundled and embedded in each SVG, so drawings look the same on every machine and on GitHub. The output looks like an Excalidraw sketch without needing Excalidraw.

## Works for any subject

| Subject | Picture | Mechanism | Concrete case |
|---|---|---|---|
| Physics, engineering, finance, ML | analogy, then a plot | the equation and the law behind it | compute a number |
| Software and systems | flow or sequence diagram | what each part does and why | trace one request |
| History and economics | timeline, actor map, causal chain | incentives and constraints | explain one event |
| Law and policy | decision tree of tests | the rule and the policy behind it | apply it to facts |
| Language, art, craft | side-by-side examples | the convention and why it works | make or critique one |

## FAQ

**What is deep-learn?** An Agent Skill: a folder with a `SKILL.md` that tells an AI assistant how to tutor. Once installed, the assistant switches into tutoring mode whenever you ask to learn or understand something.

**How is it different from asking ChatGPT or Claude to explain something?** A plain explanation is read once and forgotten. deep-learn makes you predict, answer why questions, explain back and recall, and it will not move on until you can. It also keeps a visual record you can revise from.

**Do I need Excalidraw?** No. The mind map and diagrams are SVG and HTML that open in any browser. The `.excalidraw` files are an optional extra for editing on excalidraw.com.

**Which AI agents does it work with?** It was built and tested in Claude Code. It uses the open `SKILL.md` format, so agents that load Agent Skills (installed with `npx skills add`) should be able to use it. The diagram scripts need an agent that can run Python.

**Can it teach non-technical topics?** Yes. The method adapts what a "picture", a "mechanism" and a "worked case" mean for history, law, economics, languages and crafts.

**Does it just give answers?** It teaches with short explanations and questions. If you insist, it gives a tight summary and marks the idea as not yet learned, so you can come back to it.

**Is it free?** Yes, MIT licensed.

## Repo layout

```
.claude-plugin/            Claude Code plugin and marketplace manifests
skills/deep-learn/
  SKILL.md                 the tutoring method (loaded when the skill triggers)
  references/              decomposition method; techniques and misconception patterns
  scripts/sketch.py        hand-drawn diagrams: JSON spec to SVG and .excalidraw
  scripts/mindmap.py       revision mind map: notes.json to SVG, HTML and .excalidraw
  evals/                   test cases in the `claude plugin eval` format
examples/                  three full 12-turn sessions (stuck, impatient, expert learner) with maps
docs/                      the diagram above, made with sketch.py
install.sh                 one-command install for Claude Code
tests/test_mindmap.py      run: python3 tests/test_mindmap.py
llms.txt                   summary for AI agents and search
```

## Contributing

Issues and pull requests are welcome, for new misconception patterns, subject adapters and diagram patterns. Run `python3 tests/test_mindmap.py` before sending a change. To check tutoring behaviour, run `cd skills/deep-learn && claude plugin eval .` (billed model runs).

If deep-learn helped you understand something hard, a star helps others find it.

## Licence

MIT. See [LICENSE](LICENSE).
