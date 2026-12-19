## Done when

- When a project is created or converted, I choose which model or harness does each task: orchestrating, building, testing, reviewing.
- The list is open: a model or a tool that did not exist yesterday can be named without changing Azimut.

- An older project is told that there is a choice to make, and works as before until then.

## Decisions taken elsewhere

- **The choice is written in `azimut.toml`**, changed with `/azimut choices` : see `project_choices`, built first. This is its first real case.

## To decide

- What happens when the chosen harness is out of reach: Codex only answers through Paseo.
- The default for review: a model from another family than the one that built, or a dedicated code review tool (Astra is in mind, to be tried).
