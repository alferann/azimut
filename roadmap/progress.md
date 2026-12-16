## Done when

- `azimut.py --progress` says, without opening anything, what is in progress with its next step, what comes next, what is to review, what git needs.
- It ends with the command to type next, and that command is the right one for the state of the project.
- It works on a project that has just started (no release, no `dev`, no feature) and on one where everything is delivered.
- The language follows the reader's setting, never the project.

## Decisions

- **The script writes the summary**, not Claude : same answer every time, and cheap.
- **`/clear` at the end of each cycle** : everything that matters is in the files. Never advised while something is uncommitted.

## Where in the code

- `skills/azimut/azimut.py` : `progress`, `suggest`, `read_lang`
- `skills/azimut-progress/SKILL.md`
