# Build

Part of the Azimut method. `SKILL.md`, beside this file, is read first: the sections named here (*Like this*) are there, or in the file it gives for them.

## Start

If `azimut.py --json` gives `architecture.state` as `draft`, go back to `/azimut:progress` before any branch or code, even for a fix. Otherwise, clean tree, sheet ready, no big change left to settle (*How much process*), the branch from `dev`, `status = "active"`, then `azimut.py --save "start <id>"`. This save tells the relay which decisions are the user's: make it with a new branch only, since the sheet of a feature taken up again also holds the choices of the models.
For the same reason, what the user decides later (a blocked step, a review, a discussion) goes in `Decisions` with `(answered by the user)` at the end of its line.

**Taking up a branch** : look for files not committed, a relay line still `started`, and snapshots of another tool (*Models*, `azimut.py <project> --folder <id>`), even on a clean tree. What this session did not write may belong to another still open, in any tool. Outside autopilot, if you find any such work, say what you found and **ask whether one is still at work before finishing or undoing anything**.
Before any merge or change of branch, compare any snapshot as *Models* says. A pass still `started` is settled as *Agents*, **Relay** says. With `Steps` all ticked, or a snapshot `s0`, files not committed may be the user's, a fix, or a tester's, who breaks the code to check its tests: show their diff and ask what to keep. In autopilot, `git stash -u`, said at the end: nothing is lost, and the tester runs again; where the tool does not allow it, park the feature and leave the files. Otherwise they are a step interrupted: have a builder finish and commit it first, or those files end up in another feature.

On an active feature, take its branch and merge `dev` into it before the first unticked step. One command goes to the end, with no `/clear` and no question between two steps:

1. For each unticked step, however small, `azimut.py --save "<id>: before step <n>"`, then launch one `azimut:builder` and wait for it. Its brief: the sheet, the step, the branch, how to run the tests, whether the autopilot is on, the settings that concern it. Without `Steps`, build it yourself, or launch one builder for the whole sheet when `build` is not `"session"`.
2. When it returns, do not take its word: `git log` and `git status`, its diff read, and `azimut.py --since <that save>`, which shows what it wrote in the roadmap: the step ticked, its decisions, nothing else. A line it marked `(answered by the user)` is taken out. The whole suite waits for *Deliver*. **Clean up**, below. Say one line to the user, then go on with the next step.
3. `BLOCKED` on a big change follows *A big change* in `architecture.md`, including for a question from the relay. Otherwise ask the user with AskUserQuestion and write the answer in `Decisions`. Launch a new builder once settled. A step that only the user can do (a real device, an account) waits: do the others first.
4. All steps ticked : go on with *Deliver*. A step still waits for the user : stop there and say exactly what to do.

**Clean up** : direct test output outside the project when possible. Choose fresh names and note paths as you go (see browser replies). After each test phase, close your browsers, stop your servers, then delete by name only files you made this phase and no longer need, outside the project and inside, ignored by git or not. A folder where others may write goes only once it is empty, but for a `.gitignore` that git does not track. New tests, their data and caches stay. In the project, never delete a database, data, a dependency or an `.env`. In doubt, leave the file and name it. A new file may be another session's.
After each test phase, yours or an agent's, check `git status --short --ignored` in the worktree tested, name suspected leftovers in one line and delete only what you can tie to that phase. When another tool wrote, its check in *Models* comes first, and the `TMPDIR` there stays until the merge.

## Deliver

Coming straight from *Start*, the branch is ready. Otherwise follow **Taking up a branch** in *Start*, its question included. An unticked step goes back to *Start*. Then, each one finished and committed before the next (*Agents*):

1. **`dev`** merged into the branch if it has moved, so that what is read and tested is what `dev` will be.
2. **The relay**, or what is left of it, for a medium or large feature when `relay` lists models.
3. **The full test suite**, once, by you, green: whoever comes next is told so. Then **Clean up** (*Start*), as after the tester and your own checks.
4. **The tester** : after a FAIL, what it found is fixed and it is called back: no reviewer before its PASS. It alone goes through `Done when`: you try only what it says it could not. Without one (a small feature, or none that answered), check every line yourself by using the feature, with the tool that reaches it (Playwright for a page, at phone size too; the command line; the app's own interface). Ask the user only for what no tool reaches, and say what that is.
5. **The reviewers**, and what they found fixed. Wait for every required PASS before merging.
6. **The merge** : sheet shortened with a real picture (fake data only), `Reviews` written, `Decided alone` kept until the user has seen it. Everything committed, merge `--no-ff` into `dev`, then `status = "done"` and `delivered`, `review` removed if settled, `azimut.py --save "deliver <id>"`, and delete the branch.

A feature whose code was taken out ends `retired` instead: what is tried, by the tester too, is that it is gone, not its old `Done when`.
Then stop only this session's agents for the feature and run `azimut.py --clean <id>`. Report both in one line, naming anything left.
If *Security* concerns the feature and **another** one, `security_review`, has already read the project, the whole was never read with it. So, before the merge, the sheet of `security_review` gets the unticked step
"an `azimut:reviewer`, not a builder, reads the whole project again, with <id>; findings are handled as *In autopilot* of `azimut:new` says for `security_review`"; if such a step already waits there, add <id> to it instead. If it was `done`, it goes back to `planned`, without `delivered`, and to the end of `roadmap.toml`, after the other planned features, in the `release` of <id>.
