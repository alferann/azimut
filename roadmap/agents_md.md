## Flow

1. I open a session in a project that follows Azimut and still has a `CLAUDE.md`.
2. Before I type anything, a line tells me that its instructions are now in `AGENTS.md`. Claude commits the rename before anything else.

## Done when

- At the start of a session, `CLAUDE.md` becomes `AGENTS.md`, with its git history, and the user is told at once.
- A file that git ignored is still ignored under its new name.
- Nothing is converted when Claude Code would then not read the instructions, and the message says what to change.
- What the user was doing (files not committed, a merge halfway, the branch `main`) is left as it was.
- In any other folder, the session starts without a word.

## Decisions

- **A hook of the plugin, at the start of a session**, not a rule Claude has to remember: it always happens, and the message comes before the first prompt.
- **Only with a `roadmap.toml`** : a project that does not follow Azimut is not ours to change. `/azimut:convert` does it for the others.
- **The hook renames, Claude commits** : a commit made out of sight would run the project's own hooks, slow or refusing, and stop halfway. `git mv` is immediate, and the commit, with nothing else in it, happens where its errors are seen.
- **Undone once, it is not done again** : a line in `.git/info/exclude` remembers it.
- **A private file leaves no trace in the repository** : its new name is ignored in `.git/info/exclude`, not in `.gitignore`.
- **One-line pointers for the harnesses that do not read `AGENTS.md` first** : `CLAUDE.md` with `@AGENTS.md`, so that Claude Code reads it even when a `CLAUDE.md` in a folder above would hide it; `GEMINI.md` with `@./AGENTS.md`, since Gemini CLI reads `GEMINI.md` by default and imports files with `@./`. Codex reads `AGENTS.md` as it is: nothing for it. Every instruction stays in `AGENTS.md`. Created by `/azimut:new` and `/azimut:convert`, and written after the rename, in a commit of its own so that git keeps the history.
- **Both files present: nothing is merged**, the user is told. Which one is right is not for a script to say.
- **Checked before converting** : Claude Code reads `AGENTS.md` from 2.1.277, and ignores it when a `CLAUDE.md` exists in a folder above or in the one of the session, unless its settings say to read both (tried on 2.1.353).

## Where in the code

- `skills/azimut/azimut.py` : `move_instructions`, `unread`, `read_choice`, `--session`; `hooks/hooks.json` : when it runs
