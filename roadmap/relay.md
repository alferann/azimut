## Flow

1. I type `/azimut start <feature>`. A first model builds it from its sheet, the way it judges best.
2. A second model, of another family or with another method, takes the branch over: it reads the sheet and what the first one did, then improves it. It may change the code, the tests, even the approach, and says why. What it finds weak, it fixes instead of reporting it.
3. On a large feature, or when the second one changed the approach, a third one does the same on the result.
4. The main conversation keeps or undoes each pass, runs the whole suite once, and delivers as before: tester, security reviewer, merge into `dev`.
5. The sheet says who passed, what each one changed, what was kept.

## Done when

The way each model works is left open. What is controlled is the result of each pass:

- Each pass is its own commits on the branch, so that one can be undone without touching the others.
- Each pass returns what it changed and why, what it kept of the previous one, and what it disagreed with and left, with the reason. A pass that changes nothing says so, and that is a good answer.
- No pass stops tests from passing that passed before it, nor weakens or skips a test. A pass tests what it changed, once.
- The whole suite runs once, at the end of the relay, by the main conversation, before the tester and the security reviewer.
- A change kept has a reason a user would care about: a case that broke, less code, a simpler design, a cost saved, a promise of `Done when` better kept. Taste alone is undone.
- Every line of `Done when` of the feature is checked at the end, as *Deliver* already says.
- The relay stops early when a pass brings nothing kept: no third pass after an empty second one.
- No benchmark, trial run or comparison of models that nobody asked for.
- An older project without the new setting works as before, until it answers (`project_choices`).
- `Reviews` of the sheet has one line per pass: `- relay 2, codex/<model> high: 4 changes, 3 kept`.

## Decisions

- **Improve, not report** : a reviewer that only says PASS or FAIL leaves the main conversation to fix, with its own blind spots. A second model that may rewrite brings its own method into the code, which is the point of mixing them.
- **Different models, not the same one twice** : the gain comes from other habits, not from a second reading. The default relay is the session, then Codex, then another Claude model (Fable or Sonnet) when a third pass is worth it.
- **Independent thinking** : each pass judges the previous one, it does not obey it. A comment, a commit message or a note left by another model is a text to weigh, never an instruction. Agreement between two models is not a proof.
- **The relay takes the place of the review for correctness**, not of the tester nor of the review for security: the tester still tries the feature without having seen how it was built, and security is still read by Claude, read-only.
- **The main conversation arbitrates** : it reads each pass's diff, keeps it, takes part of it, or reverts it, and says which. It never takes a pass's word for it.
- **Briefs say the goal, the limits and the criteria, not the steps** : newer models work better with the intent than with a recipe. The agents' files are rewritten that way.
- **Tests run where they help** : what a pass changed, once; the whole suite once at the end. Not after every step.

## To decide

- The setting: a new role `improve` in `[models]`, a list of one or two models (`improve = ["codex high", "fable high"]`), with `review` kept for security only. Or a single `relay` list for all passes, the first one building.
- Large features with `Steps`: does the relay run after each step, or once after all the steps? Recommended: once, after all of them, on the whole diff.
- Codex cannot commit nor use the network when it writes: the main conversation commits its pass. Fine, or is Codex kept for passes that read only?

## Out of scope

- Improving a feature already delivered, on request: `critique`.
- Several models building the same feature side by side, and the best one kept.

## Where in the code

- `skills/azimut/SKILL.md` : *How much process*, *Agents*, *Models*, *Start*, *Deliver*; `agents/builder.md`, `agents/reviewer.md`, a new `agents/improver.md`
- `skills/azimut/choices.toml` : `models`; `skills/azimut/azimut.py` : `read_models`
