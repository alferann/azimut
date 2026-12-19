## Flow

1. I type `/azimut auto <a description>`, where there is no project yet, and I leave.
2. Azimut creates the project, chooses its base, draws the smallest roadmap that makes the description true, builds it, tries it, and has its security reviewed.
3. When I come back, `/azimut:progress` takes me through it one feature at a time: what it does, what was decided without me, what I keep, change or drop.

## Done when

- A description alone gives a project that runs: repository, `AGENTS.md`, roadmap, features merged into `dev`, tests green.
- Only what the description needs is built. The rest is listed, not built.
- Each feature Azimut invented, and each choice it made, is gone through with the user, who can change it.
- Login, secrets, personal data, money, encryption: never simplified to go faster, reviewed feature by feature, then on the whole project.
- Instructions for agents are written in `AGENTS.md`, never in a new `CLAUDE.md`.

## Decisions

- **Same command, `/azimut auto`** : with a project it goes on, without one the text is the description.
- **What goes beyond the MVP is written in `Out of scope` of the first sheet**, not as ideas: the autopilot also builds the ideas, and the MVP would never end.
- **A feature that Azimut invented is itself a choice made alone** : it has a line that says why it exists, so none escapes the review.
- **The review goes one feature at a time**, not as one long table: twenty choices at once are approved without being read.
- **Small in features, never in protection** : a hole or home-made encryption costs more to take out later than a feature to add.
- **Real keys, real money, real personal data always wait for the user** : the autopilot works with fake data and test networks.
- **`AGENTS.md`** : several harnesses read it, Claude Code since 2.1.277. Claude Code ignores it when a `CLAUDE.md` exists in the folder or above (tried on 2.1.353), so this is checked when a project is created or converted.
- **The security review of the whole project is a feature, the last one** : written in the roadmap, it cannot be skipped by an interruption, and its fixes have a branch.
- **A choice changed on a delivered feature makes it `active` again** : otherwise the step is written and nothing ever builds it. Not started, it keeps its place.
- **The description goes through a file, never through a shell command** : a pasted text with a line `END` was run by the shell.
- **A fix that touches security goes back to its reviewer**, even after a PASS: otherwise code that nobody read for security is merged.
- **The details of an open hole stay in a file that git ignores** : the sheet of a parked feature is copied to `dev`, which is pushed.
- **Access from another device is a feature of its own** : its certificate makes the name of the machine public, so it waits for the user, and the rest does not wait for it.

## Edge cases

- Interrupted during the creation: a mark drawn from the description is in `AGENTS.md`, committed first. The same command finds the project again instead of creating a second one. Not the description itself: it may hold something private, and a short one
  could be found in another project.
- Interrupted in the middle of a step: the review has it finished and committed before it changes branch.
- No remote repository: nothing is pushed, and it is said. Creating one is the user's choice.
- The folder already exists and is not empty: another name is taken, nothing is overwritten.

## Where in the code

- `skills/azimut/SKILL.md` : *Autopilot*, *Security*; `skills/new/SKILL.md` : *In autopilot*; `skills/progress/SKILL.md` : the review
- `agents/reviewer.md`, `agents/builder.md` : security and cryptography
