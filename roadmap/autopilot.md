## Flow

1. I type `/azimut start <feature>` once. Its steps are built one after the other, each by a fresh agent, then it is tried, reviewed and merged into `dev`. I am only asked
   for a decision that is missing.
2. Before leaving, or on the VPS, I type `/azimut auto`. It goes on from feature to feature without asking me anything, and pushes `dev`.
3. What needs me is noted in the sheet of its feature, and it goes on with the next one.
4. When I come back, `/azimut:progress` tells me what was decided without me, with the reasons, and what waits for me.

## Done when

- `/azimut start` goes from the first unticked step to the merge into `dev` without a `/clear` and without being typed again.
- Claude tries the feature itself, in a browser or with whatever tool reaches it; the user is only asked for what no tool can reach.
- The autopilot is on with `/azimut auto [feature]` for one run, with `/azimut autopilot on` for a machine, or with `autopilot = true` in `roadmap.toml` for a project.
- `azimut.py --next` gives the next command in autopilot, never one for a feature that waits for the user, and says when nothing is left: no endless loop.
- Each choice made without the user is listed by `/azimut:progress` and on the page until they have seen it.
- `/azimut:progress` says when the autopilot is on, and where that was set.

## Decisions

- **A fresh agent per step** : the conversation that leads only keeps the decisions, the roadmap and git, so it can go on for a long time. The sheet is the brief, so what is
  missing from it shows at once.
- **`start` goes on to the merge into `dev`** : the tester and the main conversation try the feature, not the user. A merge into `dev` is local and can be undone.
- **In autopilot, `dev` is merged and pushed, never more** : `main`, tags and deployments still wait for the user.
- **It goes through everything, discussions and ideas included**, in the order of the roadmap. It invents no feature: otherwise it would never end.
- **What needs the user is noted, then it goes on** : a decision missing while building, a real device, an account, the same check failing three times. The question goes to
  `To decide`, on `dev` too, otherwise it would be lost on a branch.
- **A feature waits for the user when it has an open point and is active, or its decisions are written.** A feature not discussed yet has open points too, but those are what the discussion settles.
- **`Decided alone`, a section of the sheet**, rather than a report: it is read by the script, shown on the page, survives `/clear`, and empties as the user agrees.
- **The run beats the project, the project beats the machine.** `autopilot = false` protects a project on a machine where the autopilot is on.
- **`status = "active"` is written on `dev` before the branch is created** : it was only on the branch, so from `dev` the same feature looked as if it had not started.
- **Azimut does not touch the permissions of Claude Code** : a setting in a repository must not be able to lift them. Who wants no question at all chooses the mode of the session.

- **`dev` is merged into the branch when it is taken up again, and before its delivery** : the answer to a question is written on `dev`, and two branches that pass alone may fail together. Once more right
  after a feature is parked: otherwise git, which sees no common ancestor for the question, brings it back once answered.
- **A branch on a delivered feature is left alone** : it is a fix the user began, and nobody asked for it to be merged.

## Edge cases

- A question written as a paragraph or a numbered list counts as open all the same; otherwise the same command would come back for ever.
- A step interrupted with files not committed: the next builder finishes them. Files not committed anywhere else are the user's: it stops.
- Interrupted halfway (limit reached, machine off): the same command goes on at the first unticked step.
- `dev` moved on GitHub meanwhile: brought in at the start, merged if both sides moved; a refused push is never forced, it is said.
- A feature that waits stays on the disk of the machine that built it: only `dev` is pushed.

## Out of scope

- Which model plays each role: `model_roles`.
- Two features at the same time: `paseo_worktree`.

## Where in the code

- `skills/azimut/SKILL.md` : *Start*, *Deliver*, *Autopilot*; `agents/builder.md`
- `skills/azimut/azimut.py` : `upcoming`, `read_autopilot`, `read_sheet` (`alone`)
