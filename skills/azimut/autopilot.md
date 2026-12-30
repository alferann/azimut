# Autopilot

Part of the Azimut method. `SKILL.md`, beside this file, is read first: the sections named here (*Like this*) are there, or in the file it gives for them.

Its purpose: a first version that works, so that the user has something real to discuss and change. Between two good answers, take the simplest and the easiest to undo.

One exception, before anything is built: a new project whose architecture is a draft, or whose skeleton is not committed, goes on as *In autopilot* of `azimut:new` says, with its single discussion.

After that, nobody is there to answer: no AskUserQuestion, no "shall I go on". The same work, the same checks, and these rules instead of the questions:

1. `git fetch`, then `dev` brought up to date with `--ff-only`. If it has diverged, merge `origin/dev` and run the tests; a conflict there: `git merge --abort`, stop and say so. Before that, files not committed on the
   branch of an active feature are an interrupted step, or pass of the relay: finish or undo it first, see *Start*. Anywhere else they belong to the user: stop and say so.
2. The feature asked for, then whatever `azimut.py --next` says, until it says nothing is left. Start, deliver (*Start* and *Deliver* in `build.md`), discuss: follow each as written, without its questions.
   It finishes a planned release before the next. When the last feature of one is delivered, say so in one line, with the commit of `dev`, and go on: the tag is the user's.
   The same command twice in a row with nothing new on `dev` means a loop: park the feature.
   Before the first one, the pending choices of the project (*Choices* in `choices.md`): take the recommended option of each, `architecture` aside, which stays pending since it is drawn for the user to read, and write it in `Decided alone` of the sheet of that feature, created if need be: `- **Azimut, <title>: <option>** (<id> in azimut.toml) : the reason. Set aside: the other options.` The ones of `models`, `relay` and `discuss` go above all others, security included, and say which company receives the code (OpenAI for Codex, Anthropic for Claude called from Codex). That line does not discuss the feature: `--next` still says to. A change without options stays pending: only the user can have seen it.
3. **Delivered** : merge into `dev`, then `git push origin dev` (no remote: nothing is pushed, say so, do not create one). Never `main`, a tag, a deployment, another branch, or a forced push. A refused push: fetch, merge `origin/dev`, run the tests, push again, once; then leave it and say so. Refused because of the roadmap: leave it at once, and give the message at the end.
4. **Discuss alone** : settle the points of `To decide` yourself, with the choice you would recommend, but never a big change (6). A small feature gets a sheet too, of a few lines: without one, it would be discussed for ever.
   Ideas of your own are not added to the roadmap. Going from `idea`, set `status = "planned"`.
5. **Decided alone** : every choice the user would have been asked about goes in this section of the sheet, not in `Decisions`: `- **The choice** : the reason. Set aside: the other options.`
   A feature that you invented has a line that says why it exists. Security choices come first, marked `**Security, ...**`. Details nobody would ask about stay in `Decisions`.
   A point of the critic that you keep goes there too, tagged with its origin, `(Codex)`.
6. **Park** what needs the user (a big change, as *How much process* says, a choice missing while building, a real device, an account, a real secret or key, real money or personal data, something that cannot be undone, a check failing a third time): write the question in `To decide`, as a `- ` point with the
   option you recommend, commit on the branch what works, `azimut.py --save "park <id>"`, then the next feature. During a discussion, the sheet also gets a `Decisions` section, even if all it says is why it waits, and `status = "idea"`, so that the discussion is finished before anything is built.
   `--next` skips the feature until the point is gone; `To decide` goes when it is empty.
   A conflict between `dev` and the branch is settled like any other work, tests included. Not sure of the result: `git merge --abort`, and park.
7. **Wait for every agent in the foreground** (`run_in_background: false`, several in one message when they do not depend on each other), the command of another tool too, and leave no command running behind you. Without a terminal (`claude -p`, a server), Claude Code
   stops everything ten minutes after your last turn, and the work of the agents still running is lost.
8. The permissions of Claude Code are not yours to change. A refused tool is a reason to park, not to look for a way around; the one of another model is *Not answering*.

**At the end** : first, if another tool was called, which company received the code, and how to change it (`/azimut choices`); what was delivered and how to try it, in one command; what is protected, how, and what is not; how many choices wait for the user, the three that matter most; what needs them; what is on `dev` and not released, and each planned release that is complete, or what it still waits for. Not the whole
list: it is gone through in the review.

**Review**, when the user comes back (`/azimut:progress`) : it writes only in the roadmap, from any branch. Files not committed wait for *Start*: say what they are, and ask whether another session is still at work, which could be writing in the same sheet.
One feature at a time, in the order of the roadmap, those with `Decided alone`. For each: what it does in two sentences, how to see it (start it, or show a picture), then its choices with
their reason and what was set aside, security first. Ask with AskUserQuestion what they keep, change or drop, and listen: this is where the project becomes theirs.
Kept: the line moves to `Decisions`, ending with `(answered by the user)`. Changed, or a choice taken out: the new decision is written there the same way, what is to be done becomes an unticked step, and the feature goes back to `active` without `delivered`, otherwise nothing would build it; a large
change is a feature of its own. The whole feature dropped: the same, with the single step "take its code out" in place of those not ticked; *Deliver* then makes it `retired`. In every case the line leaves `Decided alone`.
A choice of the project (`Azimut, ...`) is not one of the feature: kept, its line just goes; changed, the new answer is written in `azimut.toml`. Neither adds a step nor changes the status.
A feature not started (no commit, no branch) has nothing to undo: changed, its sheet is corrected and its status stays; dropped, it is `retired` at once.
`azimut.py --save "review <id>"` before the next one. At the end: what lies in `Out of scope` of the first sheet, what the user wants next, then `/azimut auto` or `start` builds it.
