---
name: new
description: Start a project from nothing with the Azimut method, from the idea to a repository with its roadmap, git rules and a first running skeleton. Use when the user wants to create, start or initialize a new project or repository. For a project that already has code or planning files, use azimut:convert.
argument-hint: "[the idea, in a few words]"
---

# Azimut : new

From an idea to a repository where the first feature can start, in one conversation. The formats, the git rules and when an agent is worth it are in
`${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`, read it first. The user's own instructions (`~/.claude/CLAUDE.md`, `AGENTS.md`) say where projects live and how they are named.

## In autopilot

With `/azimut auto <description>`, nobody answers and the description is the brief. The same steps, without their questions, for an MVP: the fewest features that make the description true from one end to the other.

- **Begin with a mark** : `azimut-mvp-` and the first 12 characters of the SHA-256 of the description, as it was typed. Look for that exact mark in the `AGENTS.md` of this folder, then of the folders where projects live. Found: that project was interrupted, go on
  there, and what is not committed in it is yours. Otherwise create the folder now, never one that already holds something, with `git init` and an `AGENTS.md` whose last line is the mark, committed on `main` before anything else, then `dev`. That line stays when
  the file is written in full, until the MVP is delivered. No remote repository.
- Step 2 : answer yourself, as the person who wrote the description would. Name who it is for, and what is sensitive (*Security* in `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`). Skip the ideas they did not mention.
- Step 3 : the base you would recommend, the one with the fewest pieces.
- Step 4 : two to six features, all `planned`, in order, each with a sheet. No `idea`: the autopilot would build it. What you leave out goes in `Out of scope` of the first sheet, one line each.
  Step 5 comes first: the roadmap is committed once the skeleton runs and the hook is installed, otherwise `--next` would start a feature on nothing.
- What you chose for the whole project (name, base, storage, hosting, protection) goes in `Decided alone` of the first sheet. Each feature has, in its own sheet, a line there that says why it exists.
- The last feature is always `security_review` : an `azimut:reviewer` for security on the whole project, not on a diff, since a hole often lies between two features, then each finding becomes an unticked step, committed before the first one is settled. As a feature with steps, nothing of
  it is forgotten after an interruption.
- Step 6 : no `/clear`. Go on with *Autopilot* in `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md` until `--next` says nothing is left.

## Steps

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
   `AGENTS.md` (context, constraints, how to run and test, what is sensitive, "Method: Azimut, see /azimut"), the skeleton with one passing test and one command that runs everything.
   Never a `CLAUDE.md`: every harness reads `AGENTS.md`, Claude Code from 2.1.277. But it ignores it when a `CLAUDE.md` exists in a folder above: in that case tell the user, once, to choose
   "CLAUDE.md and AGENTS.md" in `/config`, *Project instructions*.
   First commit on `main` as `chore: ...`, `dev` from it, then `azimut.py --hook`. A remote repository only if the user asks.
6. **Finish** : `azimut.py --check`, open the page. Then close the cycle as `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md` says (*End of a cycle*) : `/clear`, then
   `/azimut:discuss <first feature>`.
