# Build

Part of the Azimut method. `SKILL.md`, beside this file, is read first: the sections named here (*Like this*) are there, or in the file it gives for them.

## Start

If `azimut.py --json` gives `architecture.state` as `draft`, go back to `/azimut:progress` before any branch or code, even for a fix. Otherwise, clean tree, sheet ready, no big change left to settle (*How much process*), the branch from `dev`, `status = "active"`, then `azimut.py --save "start <id>"`. This save tells the relay which decisions are the user's: make it with a new branch only, since the sheet of a feature taken up again also holds the choices of the models.
For the same reason, what the user decides later (a blocked step, a review, a discussion) goes in `Decisions` with `(answered by the user)` at the end of its line.
On an active feature that has a branch, take it, **merge `dev` into it** (other features may have been delivered since), and go on at the first unticked step. Files not committed there, or a relay line still `started`, that this session did not write may be the work of another one still open, in Claude Code or in another tool: outside autopilot, say what they are and **ask whether one is still at work before finishing or undoing anything**. If that branch is checked out with files not committed, a step stopped halfway: **have a builder finish and commit it before anything else** (unless `Reviews` has a relay line still `started`: then they are a pass, undone as *Agents* says; a step that another tool built is first checked against its snapshot, as a pass is), before any merge
or change of branch, or those files end up in another feature. One command goes to the end, with no `/clear` and no question between two steps:

1. For each unticked step, however small, `azimut.py --save "<id>: before step <n>"`, then launch one `azimut:builder` and wait for it. Its brief: the sheet, the step, the branch, how to run the tests, whether the autopilot is on, the settings that concern it. Without `Steps`, build it yourself, or launch one builder for the whole sheet when `build` is not `"session"`.
2. When it returns, do not take its word: `git log` and `git status`, its diff read, and `azimut.py --since <that save>`, which shows what it wrote in the roadmap: the step ticked, its decisions, nothing else. A line it marked `(answered by the user)` is taken out. The whole suite runs once, by you, after the last step and the relay (*Deliver*). Say one line to the user, then go on with the next step.
3. `BLOCKED` on a big change follows *A big change* in `architecture.md`, including for a question from the relay. Otherwise ask the user with AskUserQuestion and write the answer in `Decisions`. Launch a new builder once settled. A step that only the user can do (a real device, an account) waits: do the others first.
4. All steps ticked : the relay, or what is left of it, when `relay` lists models (*Agents*), then go on with *Deliver*. A step still waits for the user : stop there and say exactly what to do.

## Deliver

First, if files are not committed on the branch or `Reviews` has a relay line still `started`, settle them as in *Start*, its question included. Then merge `dev` into the branch, so that what is tested is what `dev` will be. Then the relay, or what is left of it (*Agents*), when `relay` lists models. Check every line of `Done when` by using the feature yourself, with the tool that reaches it (Playwright for a page, at phone size too; the command line; the app's own interface): ask the user
only for what no tool reaches, and say what that is. The full test suite, once, green, before the tester and the reviewer, who are told so; tester and reviewer passed, sheet shortened with a real picture (fake
data only), `Reviews` written, `Decided alone` kept until the user has seen it. Everything committed, merge `--no-ff` into `dev`, then `status = "done"` and `delivered`, `review` removed if settled, `azimut.py --save "deliver <id>"`, and delete the branch.
A feature whose code was taken out ends `retired` instead: check that it is gone, not its old `Done when`.
Then stop only this session's agents for the feature and run `azimut.py --clean <id>`. Report both in one line, naming anything left.
If *Security* concerns the feature and **another** one, `security_review`, has already read the project, the whole was never read with it. So, before the merge, the sheet of `security_review` gets the unticked step
"an `azimut:reviewer`, not a builder, reads the whole project again, with <id>; findings are handled as *In autopilot* of `azimut:new` says for `security_review`"; if such a step already waits there, add <id> to it instead. If it was `done`, it goes back to `planned`, without `delivered`, and to the end of `roadmap.toml`, after the other planned features, in the `release` of <id>.
