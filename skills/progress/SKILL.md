---
name: progress
description: Tell in a few lines where the project stands, pick the work up where it stopped and give the next command (Azimut method). Use after clearing the context, at the start of a session, or when the user asks where we are, what is left, what comes next, in a project that has a roadmap.toml.
argument-hint: "[project folder]"
---

# Azimut : progress

In Codex, first read `../azimut/codex.md`, in Antigravity `../azimut/antigravity.md`, from the folder of this file, and wait for its text before any command: it says what is done otherwise there; without it, commits and agents are lost.

1. Run `python3 ${CLAUDE_SKILL_DIR}/../azimut/azimut.py <project> --progress`. No page is opened: `/azimut` does that.
2. If a feature is active, read its sheet, `git log --oneline -5` and `git status` : the sheet and git hold everything the last conversation knew. Files not committed
   are work that stopped halfway, or that another session still open is doing, in Claude Code or in another tool: say what they are. *Start* and *Deliver* in `${CLAUDE_SKILL_DIR}/../azimut/build.md` ask before touching them: read that file before you go on with them.
   **Architecture: draft** in the output: nothing is built before the user's yes. Go on with *From the draft to the yes* in `${CLAUDE_SKILL_DIR}/../azimut/architecture.md`; when `AGENTS.md` has a line `azimut-mvp-...`, with the single discussion of *In autopilot* in `${CLAUDE_SKILL_DIR}/../new/SKILL.md`, whose yes lets the autopilot go on.
   Approved, but `git ls-files` shows nothing that runs: the skeleton comes before any feature, steps 6 and 7 of `azimut:new`.
3. **Decided without you** in the output: choices made in autopilot that the user has not seen. Say how many, in how many features, and offer to go through them
   now, one feature at a time: *Review*, under *Autopilot* in `${CLAUDE_SKILL_DIR}/../azimut/autopilot.md`. Never as one long list.
4. **New in Azimut** in the output: what this project has not settled. Say each one with the lines under it and the command that settles them; until then, a choice changes nothing.
   A line says that the Azimut tab of Paseo is behind: pass it on with its command, which the user runs.
5. Answer in the user's language, ten lines at most : what was just done, the next release if planned (version, goal, what is missing), what is in progress and its next step, what waits for a decision from them, what git needs
   (not committed, not pushed, to release, lines starting with `!`).
6. End with the next command, the one the script suggests unless what you read says otherwise, and offer to go on with it now. When `git check-ignore roadmap.toml` prints nothing on `dev` or a work branch, the project still commits its roadmap: `/azimut:convert` comes first.

Read only : change nothing until the user says go. The review writes, choice by choice, what they answer.
