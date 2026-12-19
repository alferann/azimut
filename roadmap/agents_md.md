## Flow

1. I open a session in a project that follows Azimut and still has a `CLAUDE.md`.
2. Before I type anything, a line tells me that its instructions are now in `AGENTS.md`. It is done and committed.

## Done when

- At the start of a session, `CLAUDE.md` becomes `AGENTS.md`, with its git history, and the user is told at once.
- A file that git ignored is still ignored under its new name.
- Nothing is converted when Claude Code would then not read the instructions, and the message says what to change.
- What the user was doing (files not committed, a merge halfway, the branch `main`) is left as it was.
- In any other folder, the session starts without a word.

## Decisions

- **A hook of the plugin, at the start of a session**, not a rule Claude has to remember: it always happens, and the message comes before the first prompt.
- **Only with a `roadmap.toml`** : a project that does not follow Azimut is not ours to change. `/azimut:convert` does it for the others.
- **One commit of its own**, with nothing else in it, so that it can be undone. Undone once, it is not done again.
- **Prepared in a separate index, the file renamed only once the commit exists** : refused, too slow or killed halfway, nothing has changed.
- **A private file leaves no trace in the repository** : its new name is ignored in `.git/info/exclude`, not in `.gitignore`.
- **Both files present: nothing is merged**, the user is told. Which one is right is not for a script to say.
- **Checked before converting** : Claude Code reads `AGENTS.md` from 2.1.277, and ignores it when a `CLAUDE.md` exists in a folder above or in the one of the session, unless its settings say to read both (tried on 2.1.353).

## Where in the code

- `skills/azimut/azimut.py` : `move_instructions`, `commit_move`, `unread`, `--session`; `hooks/hooks.json` : when it runs
