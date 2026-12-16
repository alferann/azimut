---
name: azimut-new
description: Start a project from nothing with the Azimut method, from the idea to a repository with its roadmap, git rules and a first running skeleton. Use when the user wants to create, start or initialize a new project or repository. For a project that already has code or planning files, use azimut-convert.
argument-hint: "[the idea, in a few words]"
---

# Azimut : new

From an idea to a repository where the first feature can start, in one conversation. The formats, the git rules and when an agent is worth it are in
`${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`, read it first. The user's CLAUDE.md says where projects live and how they are named.

1. **Listen** : take the idea in the user's words. Look for a note they already have about it and for what already exists, theirs or
   others': say so plainly if a tool already does the job.
2. **Frame it** with AskUserQuestion, two rounds at most, skipping what is already known : who uses it and when; what the first version must
   change for them; what it must not become; what is sensitive (data, money, public exposure); where it runs. Then propose three to five ideas the user
   did not mention, with what each costs.
3. **Choose the base** : language, framework, storage, tests, hosting. One recommendation with its reasons, the fewest pieces possible, versions checked in
   the current docs, one researcher per open question if there are several. The user confirms : it is the hardest choice to undo.
4. **Draw the roadmap** : the parts the user thinks in, then the features in order, the first one small and usable from end to end, the rest as `idea`. Show
   the list, adjust, then write `roadmap.toml` and the first feature's sheet.
5. **Lay the ground**, after the user's go : the folder, `git init` with `main` and `dev`, `.gitignore` (secrets, and Claude's files if the user keeps them out), a short
   `CLAUDE.md` (context, constraints, test command, "Method: Azimut, see /azimut"), the skeleton with one passing test and one command that runs everything.
   First commit on `main` as `chore: ...`, `dev` from it, then `azimut.py --hook`. A remote repository only if the user asks.
6. **Finish** : `azimut.py --check`, open the page. Then close the cycle as `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md` says (*End of a cycle*) : `/clear`, then
   `/azimut-discuss <first feature>`.
