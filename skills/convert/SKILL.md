---
name: convert
description: Move an existing project onto the Azimut method, with or without GSD or other planning files, by rebuilding its roadmap from the code, git history and planning files; or take the roadmap of a project that already follows Azimut out of git. Use when the user wants to convert, migrate or adopt a project, take a project off GSD, or when Azimut says that a project still commits its roadmap.
argument-hint: "[project folder]"
---

# Azimut : convert

In Codex, first read `../azimut/codex.md`, in Antigravity `../azimut/antigravity.md`, from the folder of this file, and wait for its text before any command: it says what is done otherwise there; without it, commits and agents are lost.

Two uses. `roadmap.toml` is already there, committed by an earlier Azimut: *A roadmap still in git*, and nothing else. Otherwise, *A project new to Azimut*.

## A roadmap still in git

`azimut.py --convert` makes git ignore `roadmap.toml`, `roadmap/` and `azimut.toml`, in one commit on `dev`, starts their history in `.git/azimut` and installs the hooks. The files on the disk do not change. In autopilot, do not convert: say why and stop.

1. **Look** : is another session at work there? Then fetch from the remotes (`--prune`), and search what git follows for `roadmap` and `azimut.toml`, outside these files: a README that shows a picture of `roadmap/`, a script or a rule of `AGENTS.md` that counts on them will no longer find them in a clone.
2. **Ask for the user's yes**, once told: these files leave the repository from now on; what was committed and tagged before can still be read there; what is written from now on is on this disk only, and lost with it. With it, what the search found and what you would do about it.
3. **Convert** : `azimut.py --convert`. When something is in the way, it says what and changes nothing: settle it, then run it again.
   A feature in progress is finished and delivered first, its sheet committed as before (*Where the roadmap is* in `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`). Commits to push wait for the user's go. On a public repository, where the hook refuses them, the user chooses: `git push --no-verify`, which publishes these sheets, or commits written again without these files. For that, copy the three out of the project first, and put them back on the disk before converting: it takes them as they are there.
   It ends with lines to add when the project has hooks of its own: add them, then `azimut.py --hook`.
4. **Finish** : what the search found, in a `chore:` commit, and `azimut.py --check`. Offer to push `dev`: until then the remote still shows the files. Another clone loses them when it next pulls: this disk is the one that has the roadmap. Then the end of the cycle, as below.

## A project new to Azimut

The project keeps its code and its history; it gains `roadmap.toml`, the sheets and the git rules. The formats are in
`${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`, read it first; when an agent is worth it, in `${CLAUDE_SKILL_DIR}/../azimut/subagents.md`. Nothing is deleted.

1. **Check the ground** : uncommitted work, another session at work there (stop and say so), branches, what is on the server, existing git hooks, whether
   the repository is public. Work on a `feature/roadmap` branch, whose first commit adds to `.gitignore` the three lines of step 4 of `${CLAUDE_SKILL_DIR}/../new/SKILL.md`: the roadmap never enters git. If git already follows a `roadmap/` folder that is something else, ask before anything.
2. **Read** : README, `AGENTS.md`, `CLAUDE.md`, the code's structure, `git log` by scope and by period. With GSD, `.planning/` : ROADMAP, STATE (blockers), REQUIREMENTS (v2,
   out of scope), todos, deferred items, reviews, the CONTEXT of each phase. Large project : one reader per part, each returning its features, the decisions worth
   keeping and the concerns still open, never the files themselves.
3. **Propose the parts**, two to six, as the user would name them, and the features in each : one per capability, not per phase, oversized ones split. Ask
   only where two splits are equally good.
4. **Write** `roadmap.toml`, old commit scopes or phase numbers in `scopes`, and a sheet for what is active, planned, or carries decisions worth keeping. A few lines
   each. Concerns go to `review` only after checking in the code that they are still true.
5. **Pictures** for the visible features, from a throwaway copy with fake data.
6. **Switch** : `azimut.py --hook`, and the method's section in `AGENTS.md` in place of the old ones (keep a copy of the old file), with the line on `azimut.toml` given at the top of `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`. Instructions still in
   `CLAUDE.md` or `GEMINI.md` : move them to `AGENTS.md`, which Codex and Antigravity read as it is, then leave one line in its place, `@AGENTS.md` in `CLAUDE.md` (Claude Code then reads it even when a `CLAUDE.md` in a folder above would hide it), `@./AGENTS.md` in `GEMINI.md`. No `CLAUDE.md`: create it. Never a `GEMINI.md`. If git ignores one of them, it may hold something private: say so first, and never move it into a file that git follows without the user's go. Planning files stay untouched until the user
   validates, then are archived.
   `azimut.toml` too: ask now every choice of `${CLAUDE_SKILL_DIR}/../azimut/choices.toml` that is not `optional`, but `architecture`, kept for 7, the option with `recommended = true` shown as the recommended one, as *Choices* of `${CLAUDE_SKILL_DIR}/../azimut/choices.md` says; those without options are `"seen"` without a word, the project never worked otherwise. The answers come before the end of the conversion, and a go on the rest is not one of them. Nothing to write: no file.
7. **Check** : `azimut.py --check` clean, test suite green, commit what git follows, `azimut.py --save "convert"`. Open the page and report what the conversion turned up : unpushed work, stale branches, open
   concerns. Merge into `dev` when the user agrees. Last, ask the choice `architecture` : you have just read the code, so it is quick to draw now (*From the code* in `${CLAUDE_SKILL_DIR}/../azimut/architecture.md`). No answer: it stays pending, and nothing waits for it. Then close the cycle as `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md` says (*End of a cycle*) : `/clear`,
   then `/azimut:progress`.
