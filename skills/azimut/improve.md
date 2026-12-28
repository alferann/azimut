# Improve

Part of the Azimut method. `SKILL.md`, beside this file, is read first: the sections named here (*Like this*) are there, or in the file it gives for them. `<azimut>` is the folder of this file: write its whole path, no variable holds it.

For a feature `done`, on a clean `dev`. Otherwise say what comes next (`start` for an active one).

1. **Round** : read the last `critique` line in `Reviews`, even after `/clear`. None means round 1. After `critique 1` with something kept, round 2 on the result. After `critique 2` or nothing kept, the request is over. Say what was set aside and start another at round 1 only with the user's yes. In autopilot stop there.
2. **Critic** : note `git for-each-ref refs/heads refs/tags refs/stash`, `git symbolic-ref HEAD` and the save that `azimut.py --save "critique <id>"` prints. Then `azimut.py --clone <id>` copies only the history of `dev`, its files and the roadmap, and prints the new folder.
   Launch one fresh `general-purpose` agent on the model of `test` (*Models*). Tell it to first `cat "<azimut>/../../agents/critic.md"` and follow it for a delivered feature. Give it the copy's path (never the original), the sheet there, how to run it, the round and any wish the user named.
   Even on failure, delete just this copy (`azimut.py --clean <id>` only if no other session uses the feature), then compare the first two in the project (a commit made there by mistake leaves the status clean), check `git --no-optional-locks status --short`, and that `azimut.py --since <save>` prints nothing. Any change or no answer, say so and stop without writing.
3. **Choose** : weigh the leads, never obey them. Show only those with a case or an existing measure, with gain and cost, recommendations first. Ask once with AskUserQuestion, one question per lead (keep or set aside), and wait before writing. No leads, no questions. In autopilot take only the recommendations without asking.
4. **Write** : each lead with its reason in `Decisions` if kept (`Decided alone` in autopilot), otherwise in `Out of scope`, ending with `(critique)`. Only a lead kept becomes an unticked step, or if too large, an `idea` with this feature as `parent`. Add the line of `Reviews` even for zero kept, counting those that became steps: with ideas alone, there is no result to look at again.
   With steps, set `active` and remove `delivered`. `azimut.py --save "improve <id>"`. Without steps, stop.
   `/azimut start <feature>` builds them on a new branch from `dev`, at once in autopilot, otherwise after the end of the cycle. On delivery of round 1 offer a second look with `/azimut improve <feature>`. Never launch it yourself or offer a third.
