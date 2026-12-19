---
name: discuss
description: Dig into a feature with the user before building it, miss nothing, bring ideas they had not thought of, and write its sheet (Azimut method). Use when the user wants to discuss, dig into, think through or prepare a feature or an idea of a project that has a roadmap.toml.
argument-hint: "[feature, or a few words about it]"
---

# Azimut : discuss

One conversation that ends with a sheet ready to build from. Say so and stop if the feature is a fix or obviously small: it needs no discussion.

Find the feature with `python3 ${CLAUDE_SKILL_DIR}/../azimut/azimut.py <project> --list` : the user may give an id, part of a title or a
description. Nothing given : propose, with AskUserQuestion, the next planned features without `Decisions` and the ones with open points. Nothing
matches : it is a new idea, add it. The sheet's format, the git rules and when an agent is worth it are in `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`.

In autopilot (*Autopilot* in the same file), nobody answers: take in 4 the option you would recommend, write it under `Decided alone`, write a short sheet even for a small feature, skip 5, and do not ask for the go in 7.

1. **Read first** : the sheet, its neighbours in the roadmap, the code concerned. Never ask what they answer. Check
   on the web only what the design depends on (a tool's real capability, how the best products solve it). Wide code or several outside
   questions : readers and researchers in parallel, while you go on.
2. **Look from every side**, silently : the user's real day with it; first use, empty, full, wrong, offline, twice
   at once; existing data; what happens when it fails and how the user finds out; phone and keyboard; privacy and money; undo;
   what it makes possible or breaks elsewhere; the simplest version that already helps.
3. **Try what everything rests on** : if one unverified assumption could sink the design (an API, a permission, a speed), test it now with a
   throwaway script and write the result in the sheet.
4. **Ask** with AskUserQuestion the decisions that change the result, four at most per round, two rounds at most, recommended
   option first with its reason. Settle the rest with a sensible default and list those defaults in one block.
5. **Propose three to five ideas the user did not mention** : concrete, specific to this project, each with
   what it brings and what it costs, at least one that removes something. The user sorts them: in this feature, kept as an `idea`,
   or dropped.
6. **Show it** : for anything visible, draw a mockup in the project's own style, save it as the sheet's picture.
7. **Write the sheet**, split the feature if it holds several deliverable ones, mark which steps could be built in parallel, commit `docs(roadmap): ...`.
   Open the page and ask for the go.
8. Then close the cycle as `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md` says (*End of a cycle*) : `/clear`, then `/azimut start <feature>`.
