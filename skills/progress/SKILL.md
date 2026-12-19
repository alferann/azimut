---
name: progress
description: Tell in a few lines where the project stands, pick the work up where it stopped and give the next command (Azimut method). Use after clearing the context, at the start of a session, or when the user asks where we are, what is left, what comes next, in a project that has a roadmap.toml.
argument-hint: "[project folder]"
---

# Azimut : progress

1. Run `python3 ${CLAUDE_SKILL_DIR}/../azimut/azimut.py <project> --progress`. No page is opened: `/azimut` does that.
2. If a feature is active, read its sheet, `git log --oneline -5` and `git status` : the sheet and git hold everything the last conversation knew. Files not committed
   are work that stopped halfway, say what they are.
3. **Decided without you** in the output: choices made in autopilot that the user has not seen. Start with them, feature by feature, each with its reason and what was set aside, then ask
   which ones to change (*Autopilot* in `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md` says what to do with the answer).
4. Answer in the user's language, ten lines at most besides those choices : what was just done, what is in progress and its next step, what waits for a decision from them, what git needs
   (not committed, not pushed, to release, lines starting with `!`).
5. End with the next command, the one the script suggests unless what you read says otherwise, and offer to go on with it now.

Read only : change nothing until the user says go.
