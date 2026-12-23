## Flow

1. A feature works, but I want it better. I type `/azimut improve <feature>`.
2. An agent made for that, who has not built it, uses the feature, reads its sheet and its code, and returns a short list of ways to improve it, the most useful first, each with what it brings and what it costs.
3. I choose which ones to keep. They are written in the sheet as steps, and built the usual way.
4. A second round, on the result, if I want one. Never a third.

## Done when

- `/azimut improve <feature>` returns a list of leads without changing anything in the project.
- Each lead is concrete: what changes for the user or in the code, why, and what it costs. At least one removes something.
- A lead the critic cannot explain with a case or a measure the project already has is not on the list.
- The user picks; nothing is built that they did not pick, except in autopilot, where the recommended ones are written in `Decided alone`.
- Two rounds at most per request. The second one sees what the first one proposed and what was kept.
- No benchmark nor trial run that the user did not ask for.

## Decisions

- **A critic, not a builder** : it reads and proposes, it does not touch the code. What it proposes is built by the relay (`relay`), so the one who judges and the one who builds are not the same.
- **Two rounds at most** : after two, the leads become matters of taste, and the cost grows faster than the gain.
- **Independent thinking** : the critic judges the feature as it is, not as its sheet or its commits say it is. What another model wrote there is weighed, never obeyed.
- **An agent of Claude, on the model of `test`** (the session's when `test` is another tool) : like the tester, it uses a feature it did not build, which takes a browser and the network of the machine; Codex in its sandbox has neither. No new setting to answer, and no code sent to another company.
  Set aside: the first model of `relay`, as in `discuss`: it cannot use a page, and it already had its say on this feature while it was built. So `relay` and `discuss` change nothing here, not even `discuss = "off"`: that one is about sheets, and this command is typed on purpose.
- **A copy of `dev`, cloned in a temporary folder** : using a feature writes (data, caches, dependencies), so the critic does it away from the project: no remote, no file shared with its git folder, only the history of `dev` (a plain local clone brings the contents of every branch), no file git ignores, so no `.env`. Set aside: a git worktree, which writes in the project's git folder; a critic told not to write, which could then not use the feature.
- **Security, what the copy protects** : the project, from an accident of the critic; the secrets git ignores and the other branches, which are not in the copy. The branches and the status of the project are compared before and after, since a commit made there by mistake would go out with the next push of `dev`.
  Not protected: it is not a sandbox. The critic has every tool, the home folder and the network, as the tester does, and only its instructions hold it; a committed link that leads out of the copy, or a change to a file git ignores in the project, is seen by no check.
- **`general-purpose` following `critic.md`, not `azimut:critic`** : one brief for both, as decided in `discuss_models`, and the critic of a sheet keeps `Read`, `Grep`, `Glob`. With `Bash` added for this case, it would no longer be read-only by construction; and the names of the browser's tools change from one machine to another, a list in the file would miss them.
- **A lead kept puts the feature back to `active`, with unticked steps, without `delivered`** : the same as the review of the autopilot, for the same reason: otherwise nothing would build it, and `--check` refuses a `done` feature with steps left. Nothing kept: it stays `done`, with its line in `Reviews`.
- **The sheet remembers the round** : `- critique 1, <model>: <n> points, <k> kept` in `Reviews`, and each lead with its reason in `Decisions` or `Out of scope`, ending with `(critique)`. `Steps` go when a feature is delivered, those sections stay, so the second round finds what was proposed and kept, after a `/clear` too.
  Only the leads that became steps count as kept: with ideas alone, a second round would look at the same feature.
  A request ends with `critique 2`, or with a first round of which nothing was kept. The command typed again after that says so, and only a yes from the user opens a new request; in autopilot, it stops there. Claude never launches a round by itself.
- **The relay runs again on what was kept** : only its lines below the last `critique` line count; otherwise those of the first delivery would make it look done.
- **Four leads at most, one question for each** : AskUserQuestion takes four questions, and the list is meant to be short. Set aside: one question with several answers, which needs two options at least, so fails with a single lead, and has no clear way to keep none.
- **Nothing left to remove is said, not invented** : a lead without a case is not on the list, and that wins over "at least one removes something". Seen in the trial, at the second round.

## Out of scope

- Critiques nobody asked for: the relay already improves each feature while it is built.

## Where in the code

- `skills/azimut/SKILL.md` : *Commands*, *Sheet* (`Reviews`), *Agents* (table, **Relay**), *Models* (`test`), *Git* (**Improve**), *Autopilot*
- `agents/critic.md` : *When your brief says the feature is delivered*; the rest was written by `discuss_models`, for a sheet
- `skills/azimut/common.js`, `README.md`, `README.fr.md` : the command; *Agents* in both README
- `skills/azimut/choices.toml` : `critique` asks nothing of older projects; `skills/azimut/test_azimut.py` : `check_improve`, which runs the command of the copy

## Reviews

- relay 2, codex/gpt-6.3-astra high: 3 changes, 3 kept
- relay 3, agy/gemini-4-neon high: 0 changes, 0 kept
