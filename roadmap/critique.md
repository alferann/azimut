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

## Out of scope

- Critiques nobody asked for: the relay already improves each feature while it is built.

## Where in the code

- `skills/azimut/SKILL.md` : *Commands*, *Agents*; `agents/critic.md`, written by `discuss_models` for a sheet, gets the case of a feature delivered
