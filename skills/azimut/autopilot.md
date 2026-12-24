# Autopilot

Part of the Azimut method. `SKILL.md`, beside this file, is read first: the sections named here (*Like this*) are there, or in the file it gives for them.

Its purpose: a first version that works, so that the user has something real to discuss and change. Between two good answers, take the simplest and the easiest to undo.

Nobody is there to answer: no AskUserQuestion, no "shall I go on". The same work, the same checks, and these rules instead of the questions:

1. `git fetch`, then `dev` brought up to date with `--ff-only`. If it has diverged, merge `origin/dev` and run the tests; a conflict there: `git merge --abort`, stop and say so. Before that, files not committed on the
   branch of an active feature are an interrupted step, or pass of the relay: finish or undo it first, see *Start*. Anywhere else they belong to the user: stop and say so.
2. The feature asked for, then whatever `azimut.py --next` says, **run from `dev`**, until it says nothing is left. Start, deliver, discuss: follow each as written, without its questions.
   The same command twice in a row with nothing new on `dev` means a loop: park the feature.
   Before the first one, on `dev`, the pending choices of the project (*Choices* in `choices.md`, step 1 included: what the user answered on a branch wins): take the recommended option of each, and write it in `Decided alone` of the sheet of that feature, created if need be: `- **Azimut, <title>: <option>** (<id> in azimut.toml) : the reason. Set aside: the other options.` The ones of `models`, `relay` and `discuss` go above all others, security included, and say which company receives the code (OpenAI for Codex, Anthropic for Claude called from Codex). One commit for both. That line does not discuss the feature: `--next` still says to. A change without options stays pending: only the user can have seen it.
3. **Delivered** : merge into `dev`, then `git push origin dev` (no remote: nothing is pushed, say so, do not create one). Never `main`, a tag, a deployment, another branch, or a forced push. A refused push: fetch, merge `origin/dev`, run the tests, push again, once; then leave it and say so.
4. **Discuss alone** : settle the points of `To decide` yourself, with the choice you would recommend. A small feature gets a sheet too, of a few lines: without one, it would be discussed for ever.
   Ideas of your own are not added to the roadmap. Going from `idea`, set `status = "planned"`.
5. **Decided alone** : every choice the user would have been asked about goes in this section of the sheet, not in `Decisions`: `- **The choice** : the reason. Set aside: the other options.`
   A feature that you invented has a line that says why it exists. Security choices come first, marked `**Security, ...**`. Details nobody would ask about stay in `Decisions`.
   A point of the critic that you keep goes there too, tagged with its origin, `(Codex)`.
6. **Park** what needs the user (a choice missing while building, a real device, an account, a real secret or key, real money or personal data, something that cannot be undone, a check failing a third time): write the question in `To decide`, as a `- ` point with the
   option you recommend, and commit it on the branch with what works. Merge `dev` into the branch, then bring the sheet to `dev` (`git checkout dev`, `git checkout <branch> -- roadmap/<id>.md`), commit `docs(roadmap): park <id>`, push `dev`,
   and **merge `dev` into the branch once more**: without that, git brings the question back after the user has answered it. Then the next feature. During a discussion there is no branch yet: write the question straight on `dev`, with a
   `Decisions` section, even if all it says is why it waits, and `status = "idea"`, so that the discussion is finished before anything is built. `--next` skips the feature until the point is gone; `To decide` goes when it is empty.
   A conflict between `dev` and the branch is settled like any other work, tests included. Not sure of the result: `git merge --abort`, and write the question directly in the sheet of `dev`: copying the one of the branch would erase an answer.
7. **Wait for every agent in the foreground** (`run_in_background: false`, several in one message when they do not depend on each other), the command of another tool too, and leave no command running behind you. Without a terminal (`claude -p`, a server), Claude Code
   stops everything ten minutes after your last turn, and the work of the agents still running is lost.
8. The permissions of Claude Code are not yours to change. A refused tool is a reason to park, not to look for a way around; the one of another model is *Not answering*.

**At the end** : first, if another tool was called, which company received the code, and how to change it (`/azimut choices`); what was delivered and how to try it, in one command; what is protected, how, and what is not; how many choices wait for the user, the three that matter most; what needs them; what is on `dev` and not released. Not the whole
list: it is gone through in the review.

**Review**, when the user comes back (`/azimut:progress`) : first, an interrupted step (files not committed on the branch of an active feature) is finished and committed by a builder, or undone if it is a pass of the relay, after the question of *Start*; files anywhere else are the user's, ask.
Only then go to `dev`. One feature at a time, in the order of the roadmap, those with `Decided alone`; for an active feature with a branch, merge `dev` into it, then read its sheet there: it may say more than the one of `dev`. For each: what it does in two sentences, how to see it (start it, or show a picture), then its choices with
their reason and what was set aside, security first. Ask with AskUserQuestion what they keep, change or drop, and listen: this is where the project becomes theirs.
Kept: the line moves to `Decisions`. Changed, or a choice taken out: the new decision is written in `Decisions`, what is to be done becomes an unticked step, and the feature goes back to `active` without `delivered`, otherwise nothing would build it; a large
change is a feature of its own. The whole feature dropped: the same, with the single step "take its code out" in place of those not ticked; *Deliver* then makes it `retired`. In every case the line leaves `Decided alone`.
A choice of the project (`Azimut, ...`) is not one of the feature: kept, its line just goes; changed, the new answer is written in `azimut.toml`, in the same commit. Neither adds a step nor changes the status; `azimut.toml` goes to `dev` with the sheet.
A feature not started (no commit, no branch) has nothing to undo: changed, its sheet is corrected and its status stays; dropped, it is `retired` at once.
An active feature with a branch is answered on that branch, then its sheet goes to `dev` the way rule 6 brings a parked one: written on one side only, the answer would come back as a conflict. Outside autopilot, the review pushes nothing: offer it at the end.
Commit `docs(roadmap): review <id>` on `dev` before the next one, so that a review stopped halfway goes on where it was. At the end: what lies in `Out of scope` of the first sheet, what the user wants next, then `/azimut auto` or `start` builds it.
