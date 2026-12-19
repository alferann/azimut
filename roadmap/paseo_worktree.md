## Flow

1. On the sheet of a planned feature, I press **In its own workspace**.
2. Paseo creates a workspace on `feature/<id>`, from `dev`, with an agent whose prompt holds `/azimut start <id>`. I press Enter.
3. Meanwhile, I go on with another feature in the first workspace.
4. Once delivered, the branch is merged into `dev`, and the workspace archived.

## Done when

- The button exists only in Paseo, and only for a feature ready to start.
- The branch starts from the local `dev`, with the name the git rules expect; the commit hook works there.
- `/azimut deliver` works from such a workspace, and from a plain checkout as today.
- In the first workspace, a feature started elsewhere shows as in progress, not as a mistake.
- Nothing is lost if the workspace is archived with uncommitted work: Paseo keeps it, and the page says where it is.

## Decisions

- **Paseo creates the worktree**, not Azimut: it already lists, archives and cleans them.
- **The merge happens where `dev` is checked out**: git refuses the same branch in two worktrees. `/azimut deliver` finds that folder and merges there, if it is clean; otherwise it says what to commit first.
- **The page reads the status of a feature from its own branch** when it has one: `status = "active"` is written there, not on `dev`.

## To decide

- Files ignored by git (`CLAUDE.md`, `.env`) are missing from a new worktree. Paseo has a `worktree-include` plugin that copies them: rely on it, or warn only?

## Where in the code

- `skills/azimut/SKILL.md` : *Start*, *Deliver*
- `skills/azimut/azimut.py` : `build`, `check_git`, `hook_target`
