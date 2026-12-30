---
name: discuss
description: Dig into a feature with the user before building it, miss nothing, bring ideas they had not thought of, and write its sheet (Azimut method). Use when the user wants to discuss, dig into, think through or prepare a feature or an idea of a project that has a roadmap.toml.
argument-hint: "[feature, or a few words about it]"
---

# Azimut : discuss

In Codex, first read `../azimut/codex.md`, in Antigravity `../azimut/antigravity.md`, from the folder of this file, and wait for its text before any command: it says what is done otherwise there; without it, commits and agents are lost.

One conversation that ends with a sheet ready to build from. A fix or an obviously small feature needs only the check for a big change in step 4: settle it, then stop.
The first feature of a new project, whose sheet has its `Decisions` and a point in `To decide`, was discussed in `azimut:new`: settle that point only, as 4 says, then 7 and 8.

Find the feature and `settings.discuss` together with `python3 ${CLAUDE_SKILL_DIR}/../azimut/azimut.py <project> --json`. The user may give an id, part of a title or a
description. Nothing given : propose, with AskUserQuestion, the next planned features without `Decisions` and the ones with open points. Nothing
matches : it is a new idea, add it. The sheet's format and the git rules are in `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`, when an agent is worth it in `${CLAUDE_SKILL_DIR}/../azimut/subagents.md`.

When `git check-ignore roadmap.toml` prints nothing, the project still commits its roadmap: `/azimut:convert` comes first.

In autopilot (*Autopilot* in `${CLAUDE_SKILL_DIR}/../azimut/autopilot.md`), nobody answers: park the feature on a big change, otherwise take in 4 the option you would recommend, write it under `Decided alone`, with the points of the critic you keep and their origin, skip 5, and do not ask for the go in 7. A small feature, without a big change, goes straight to 7: a short sheet and `status = "planned"`, or it would be sent back here for ever.

1. **Read first** : as soon as the feature is found, if `settings.discuss` names a model, launch it once as the critic (*Agents*, **Critic** in `${CLAUDE_SKILL_DIR}/../azimut/subagents.md` and *Models* in `${CLAUDE_SKILL_DIR}/../azimut/models.md`).
   Otherwise skip the critic of the sheet and its `Reviews` line. The opponent of a big change in step 4 is still required. One that already waits in `To decide` : one call for both, as **Critic** says.
   Read the sheet, its neighbours in the roadmap and the code concerned without waiting. Never ask what they answer. Search
   only what the design depends on (**Research** in the same file). Wide code or several outside
   questions : readers and researchers in parallel, while you go on.
2. **Look from every side**, silently : the user's real day with it; first use, empty, full, wrong, offline, twice
   at once; existing data; what happens when it fails and how the user finds out; phone and keyboard; privacy and money; undo;
   what it makes possible or breaks elsewhere; the simplest version that already helps.
3. **Try what everything rests on** : if one unverified assumption could sink the design (an API, a permission, a speed), test it now with a
   throwaway script and write the result in `Research`.
   Just before step 4, collect the critic's answer. Wait only for the time left of ten minutes from launch. On failure or timeout, stop any outstanding call, say why in one line and go on without a replacement, but for the choice of a big change.
   Even if your own test is done, weigh any `Risk` it returned. Test it if it is the one that matters and still unverified, otherwise say in one line why you did not.
4. **Ask**. A big change first (*How much process* in `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`), alone, as *A big change* in `${CLAUDE_SKILL_DIR}/../azimut/architecture.md` says: the rest hangs on its answer. Then with AskUserQuestion the decisions that change the result, four at most per round, two rounds at most, recommended
   option first with its reason. Settle the rest with a sensible default and list those defaults in one block.
   The critic's points kept become questions, defaults or ideas, each tagged with its origin, `(Codex)`. Give each point set aside one line with the reason.
5. **Propose three to five ideas the user did not mention** : concrete, specific to this project, each with
   what it brings and what it costs, at least one that removes something, those of the critic you keep with their origin. The user sorts them: in this feature, kept as an `idea`,
   or dropped.
6. **Show it** : for anything visible, draw a mockup in the project's own style, save it as the sheet's picture.
7. **Write the sheet**. For each critic called, append one line in `Reviews` (*Sheet*), counting the numbered points and how many you used, or `left out` with the reason.
   Nothing left in `To decide` : an `idea` becomes `planned`, or it would not be started.
   Split the feature if it holds several deliverable ones, mark which steps could be built in parallel. On a feature already started, what the user decided ends with `(answered by the user)`.
   Outside autopilot, if releases are planned and the feature has none, ask which one it joins. With none planned and several features to follow, offer to draw the first releases.
   Then `azimut.py --save "discuss <id>"`. Open the page and ask for the go.
8. Then close the cycle as `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md` says (*End of a cycle*) : `/clear`, then `/azimut start <feature>`.
