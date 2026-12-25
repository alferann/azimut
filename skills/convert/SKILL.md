---
name: convert
description: Move an existing project onto the Azimut method, with or without GSD or other planning files, by rebuilding its roadmap from the code, git history and planning files. Use when the user wants to convert, migrate or adopt a project, or take a project off GSD.
argument-hint: "[project folder]"
---

# Azimut : convert

In Codex, first read `../azimut/codex.md`, in Antigravity `../azimut/antigravity.md`, from the folder of this file, and wait for its text before any command: it says what is done otherwise there; without it, commits and agents are lost.

The project keeps its code and its history; it gains `roadmap.toml`, the sheets and the git rules. The formats are in
`${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`, read it first; when an agent is worth it, in `${CLAUDE_SKILL_DIR}/../azimut/subagents.md`. Nothing is deleted.

1. **Check the ground** : uncommitted work, another session at work there (stop and say so), branches, what is on the server, existing git hooks, whether
   the repository is public. Work on a `feature/roadmap` branch.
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
   `azimut.toml` too, on this branch: ask now every choice of `${CLAUDE_SKILL_DIR}/../azimut/choices.toml` that is not `optional`, the option with `recommended = true` shown as the recommended one, as *Choices* of `${CLAUDE_SKILL_DIR}/../azimut/choices.md` says; those without options are `"seen"` without a word, the project never worked otherwise. The answers come before the commit, and a go on the rest is not one of them. Nothing to write: no file.
7. **Check** : `azimut.py --check` clean, test suite green, commit. Open the page and report what the conversion turned up : unpushed work, stale branches, open
   concerns. Merge into `dev` when the user agrees. Then close the cycle as `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md` says (*End of a cycle*) : `/clear`,
   then `/azimut:progress`.
