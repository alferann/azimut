---
name: azimut
description: Azimut, a light method to run a project (roadmap.toml, one sheet per feature, git). Use when the user asks where a project or all their projects stand, wants the overview / timeline / frise / versions, has an idea to note, starts, delivers or releases a feature, wants a delivered one made better, wants to see or change how Azimut works on a project (its choices), or wants Claude to go on alone (autopilot). To dig into a feature use azimut:discuss, to start a project azimut:new, to move an existing one onto the method azimut:convert.
argument-hint: "[all | idea <text> | start <feature> | auto [feature, or the description of a new project] | autopilot <on|off> | choices [what to change] | deliver <feature> | improve <feature> | release <x.y> | lang <en|fr> | theme <neon|graphite>]"
---

# Azimut

In Codex, first read `codex.md`, in Antigravity `antigravity.md`, from the folder of this file, and wait for its text before any command: it says what is done otherwise there; without it, commits and agents are lost.

- `roadmap.toml` : the parts of the project and the list of features. What exists, what comes next.
- `roadmap/<id>.md` : the sheet of a feature. The user reads it in the page, Claude builds from it, an agent gets it as its
  brief: one text, never two. `roadmap/<id>.webp|png|svg` and `roadmap/<id>__<caption>.*` are its pictures.
- `azimut.toml` : how Azimut works on this project, one key per choice. What there is to choose is in `${CLAUDE_SKILL_DIR}/choices.toml`.
  The plugin gives it to Claude when a session starts and after a compaction. Other harnesses find it by one line of `AGENTS.md`, to add when it is missing there and you write `azimut.toml` (no `AGENTS.md`: do not create one for it):
  `Settings of the Azimut method for this project: azimut.toml, if it exists. Read it before working with the method.`
- git : when. Dates, versions and what is in production are read from it, never written by hand.

Nothing else is written: no phase folder, no state file, no report.

## Where the roadmap is

`roadmap.toml`, `roadmap/` and `azimut.toml` stay on this disk. Git ignores all three. Never force them into a commit with `git add -f`: deleted later, they stay in its history.

- **One for all branches and worktrees** : in the main folder, the one where `.git` is a folder (`git rev-parse --path-format=absolute --git-common-dir` gives its path). Read and write it there, whatever is checked out; a brief gives its whole path. `azimut.py` finds it from anywhere.
- **Its history** lives in `.git/azimut`. After a change, run `azimut.py --save "<what changed>"`, then `--check`. The views `--json`, `--stdout` and `--all` never save or restore files.
  Checking out an old tag or branch that tracked these files can silently overwrite them. Run `azimut.py --save "before checkout"` first. Stop if it fails or prints no save ID. Once back, run `azimut.py --check` to restore missing files. Never use `git clean -x` or stash with `-a`, which take them away.
- **A clone has none** : `AGENTS.md` names the method, commits name features, and there is no roadmap: it is on another disk. Say so and stop, never write a new one. In a clone older than the conversion, `azimut.py` gives the command that takes back the last version committed: only if the user says that the work goes on from this disk.
- **A project that still commits it** (on `dev` or a work branch, `git check-ignore roadmap.toml` prints nothing) : read it and say where it stands, but `/azimut:convert`, with the user's yes, comes before anything is written in it. One exception: a feature in progress that the conversion names as being in the way is finished and delivered first, as that project did until then, its sheet committed with the code wherever this method says `azimut.py --save`. In autopilot, stop there and say why.

## Files to read

Six sections have a file of their own, beside this one in `${CLAUDE_SKILL_DIR}`, and keep their name everywhere. Before what its line says, read the whole file with a tool, never from memory, and again after a compaction: its rules hold as much as those written here.

| Section | File | Read it before |
| --- | --- | --- |
| *Agents* | `subagents.md` | building, delivering or improving anything, a small feature too; launching any agent |
| *Models* | `models.md` | building, delivering or improving anything, a small feature too; launching an agent of Azimut or calling another model |
| *Choices* | `choices.md` | `/azimut choices`; asking, settling or changing anything of `azimut.toml`, in autopilot too |
| *Architecture* | `architecture.md` | reading or writing `roadmap/architecture.md` |
| *Release* | `release.md` | `/azimut release` |
| *Autopilot* | `autopilot.md` | anything done in autopilot; going through a `Decided alone` with the user. In Codex `codex_autopilot.md` with it, in Antigravity `antigravity_autopilot.md`, before any command |

On with `/azimut auto`, for that run. Otherwise `/azimut start`, `/azimut deliver` and `/azimut improve` are in autopilot when `azimut.py --progress` says `Autopilot: on`. With `/azimut start <feature>`, say at the start that it is on.

## Commands

`azimut.py` below is `python3 ${CLAUDE_SKILL_DIR}/azimut.py`. Commands are written in English, whatever the user's language.

- `/azimut` : run `azimut.py <project>`, which opens the page, then say in a few lines what is active, what comes next, what is marked for review.
- `/azimut:progress` : the same in a few lines of chat, without the page, with the next command. The way back in after `/clear`.
- `/azimut all` : run `azimut.py --all <folder>`, the page of all projects. The folder holds the user's repositories; from inside one, its parent is the default. Then one line per project that needs something.
- `/azimut idea <text>` : add a feature with `status = "idea"`, in its part, with a one-sentence `goal`.
- `/azimut start <feature>`, `/azimut deliver <feature>`, `/azimut release <x.y>` : the steps below, *Release* for the last.
- `/azimut improve <feature>` : a critic who did not build it tries a delivered feature. The user picks what to build. Autopilot takes the recommendations. See **Improve** under *Git*.
- `/azimut auto [feature]` : start and deliver without asking anything, then the next features. See *Autopilot*.
- `/azimut auto <description>` : creates a project, asks in one discussion, builds its MVP. First look for the mark of the description, see *In autopilot* of `${CLAUDE_SKILL_DIR}/../new/SKILL.md`: a project it already began is gone on with, whatever state it is in. No mark, and no `roadmap.toml` here or above: a new project, but if there is code, say that `/azimut:convert` comes first, and stop. Follow *In autopilot*, then *Autopilot*. In any other project, a description that matches no feature is
  a new one: add it, discuss it alone, build it.
- `/azimut autopilot <on|off>` : run `azimut.py --autopilot <on|off>`, for this machine, all projects. For one project, `autopilot = true` (or `false`) in its `azimut.toml`.
- `/azimut choices [what to change]` : settles what is new in Azimut for this project, shows or changes what was settled. See *Choices*.
- `<feature>` is whatever the user remembers: an id, part of a title, a description. Run `azimut.py --list`, take the match and say which;
  ask only when several fit. With no argument, offer the likely ones. Never send the user to look for an id.
- `/azimut lang <en|fr>` : run `azimut.py --lang <en|fr>`, the language of the pages and the messages. It belongs to the user, not to the project;
  the switch at the top of a page only lasts for that visit.
- `/azimut theme <neon|graphite>` : run `azimut.py --theme <neon|graphite>`, the look of the pages, also the user's own. Then run `azimut.py` again to show it.
- `azimut.py --check` lists what disagrees between the files and git, and breaches of the git rules.
  Run it after a change to the roadmap and at the start of a session on a project; fix what it reports. Three exceptions: a roadmap still committed waits for `/azimut:convert`, with the user's yes; a setting it does not know comes from a newer Azimut, leave it in the file; "New in Azimut" is for the user to settle, with `/azimut choices`.

## roadmap.toml

At the top: `project`, `summary`, and `architecture` if it has one: `"draft"` means no code before the user's yes (*Architecture*).

`[[area]]` : `id`, `title`, `summary`. The parts the user thinks in (for a trading app: journal, investment, backtest), not the technical layers.

`[[feature]]` : `id` (snake_case, also the commit scope and branch name), `title`, `area`, `status` (`idea`,
`planned`, `active`, `done`, `retired`), `goal` (one sentence, what it changes for the user), and when useful `parent` (the
feature it grows from, possibly in another part), `review` (one text or a list: why a delivered feature needs attention),
`delivered` (date), `scopes` (old commit scopes, wildcards allowed). Planned features are in the intended order.

`[[release]]`, if releases are planned, in their order: `version` (`"0.1"`, for the tag `v0.1`), `goal` (one sentence, what the user can do with it). A feature joins one with `release = "0.1"`, an idea may have none. The features of a release are built before those of the next. Its progress is counted, never written.

## Sheet

Short, in the project's language, no personal data, no secret (nor in `roadmap.toml`, `AGENTS.md` or a commit message, whatever the user's description says). Only the sections that have something to say, in this order:
`Flow`, `Done when`, `Decisions` (each with its reason), `Decided alone` (autopilot only), `Edge cases`, `To decide`, `Steps` (`- [ ]`, large features only), `Out of scope`,
`Where in the code`, `Reviews`. In French: `Parcours`, `Terminée quand`, `Décisions`, `Décidé seul`, `Cas limites`, `À décider`, `Étapes`, `Hors périmètre`,
`Repères dans le code`, `Relectures`. Once delivered, it shrinks to what it does, the decisions, what was set aside, where the code is and the reviews. A planned
feature counts as ready when its sheet has a `Decisions` section.

`Reviews` has one line per review, second readings included, none for what the tester reports: `- correctness, codex/gpt-6.3-astra high: 5 reported, 3 true`, true when you have checked that the case happens, fixed or not. The name is the one the tool gives (*Models*), not the one asked for.
A role taken over says it there with the reason, `- correctness, claude-opus-5-5 in place of codex (not signed in): 2 reported, 1 true`; for `build` or `test`, a line without the count.
A pass of the relay, numbered after the build, which is 1: `- relay 2, codex/gpt-6.3-astra high: 4 changes, 3 kept`; one left out, `- relay 3, fable high left out (out of quota)`; while it runs, `- relay 3, fable high: started after 3efb76d`, the commit it began from.
The critic of a discussion: `- discussion, codex/gpt-6.3-astra medium: 6 points, 2 kept`, `second reading` and so on for a sheet discussed again; one that does not answer, `- discussion, codex/gpt-6.3-astra medium left out (not signed in)`.
The page adds up the lines of the relay and of the discussions for each model: one left out or still running keeps its full name, the value asked for.
The critic of a delivered feature, with its round: `- critique 1, claude-opus-5-5 high: 4 points, 2 kept`.

## How much process

| Size | Process |
| --- | --- |
| Fix or small feature | branch, code, tests, merge |
| Medium feature | discuss, build, relay, tester and reviewer |
| Large feature | discuss, split, `Steps` in the sheet, one fresh builder per step, relay, tester and reviewer |

Tick each of the `Steps` once its commit is made. One that ends with `(codex)` or `(antigravity)` was built in a session of that tool; nothing else sets it apart. A decision made while building goes into the sheet at once.

## Git

- `main` : production only, one tag `vX.Y` per release. `dev` : integration. No work directly on either.
- `feature/<id>`, `fix/<id>_<detail>`, `experiment/<id>_<detail>` start from `dev`, return with
  `git merge --no-ff`, then are deleted.
- Commits : `feat(<id>): ...`, `fix(<id>): ...`, in English. One intent each, made as soon as it works and its tests pass, not at the end of the day. The body says why, and
  which files if the subject does not make it obvious.
- `chore: ...` is the only commit allowed straight on `dev`.
- Deployed projects : `release/x.y`, short-lived, from `dev`, checked in pre-production, fixes only. Others :
  release straight from `dev`.
- `azimut.py --hook`, once per clone, installs two hooks: `commit-msg` refuses the rest, `pre-push` refuses to publish the roadmap and says what to do. Never bypass them with `--no-verify`: only the user can decide to.
- `CLAUDE.md` staged as renamed to `AGENTS.md` : the hook that starts a session did it, it is nobody's work in progress. Commit it alone before anything else: `git commit -m "chore: move the instructions of agents to AGENTS.md" -- CLAUDE.md AGENTS.md`.
  Then write a new `CLAUDE.md` whose only line is `@AGENTS.md`, and commit it alone too, `chore: CLAUDE.md points to AGENTS.md` (in two commits, git keeps the history of the renamed file). If git ignores it, it is written without being committed.
- Pushing, tagging, deploying, and merging into `main` always wait for the user's go; the autopilot pushes `dev`, and only `dev`. Offer to push `dev` when a feature is delivered: until then it exists on one disk.

**Start** : clean tree, sheet ready, the branch from `dev`, `status = "active"`, then `azimut.py --save "start <id>"`. This save tells the relay which decisions are the user's: make it with a new branch only, since the sheet of a feature taken up again also holds the choices of the models.
For the same reason, what the user decides later (a blocked step, a review, a discussion) goes in `Decisions` with `(answered by the user)` at the end of its line.
On an active feature that has a branch, take it, **merge `dev` into it** (other features may have been delivered since), and go on at the first unticked step. Files not committed there, or a relay line still `started`, that this session did not write may be the work of another one still open, in Claude Code or in another tool: outside autopilot, say what they are and **ask whether one is still at work before finishing or undoing anything**. If that branch is checked out with files not committed, a step stopped halfway: **have a builder finish and commit it before anything else** (unless `Reviews` has a relay line still `started`: then they are a pass, undone as *Agents* says; a step that another tool built is first checked against its snapshot, as a pass is), before any merge
or change of branch, or those files end up in another feature. One command goes to the end, with no `/clear` and no question between two steps:

1. For each unticked step, however small, `azimut.py --save "<id>: before step <n>"`, then launch one `azimut:builder` and wait for it. Its brief: the sheet, the step, the branch, how to run the tests, whether the autopilot is on, the settings that concern it. Without `Steps`, build it yourself, or launch one builder for the whole sheet when `build` is not `"session"`.
2. When it returns, do not take its word: `git log` and `git status`, its diff read, and `azimut.py --since <that save>`, which shows what it wrote in the roadmap: the step ticked, its decisions, nothing else. A line it marked `(answered by the user)` is taken out. The whole suite runs once, by you, after the last step and the relay (*Deliver*). Say one line to the user, then go on with the next step.
3. `BLOCKED` : ask the user with AskUserQuestion, write the answer in `Decisions`, launch a new builder. A step that only the user can do (a real device, an account) waits: do the others first.
4. All steps ticked : the relay, or what is left of it, when `relay` lists models (*Agents*), then go on with **Deliver**. A step still waits for the user : stop there and say exactly what to do.

**Deliver** : first, if files are not committed on the branch or `Reviews` has a relay line still `started`, settle them as in **Start**, its question included. Then merge `dev` into the branch, so that what is tested is what `dev` will be. Then the relay, or what is left of it (*Agents*), when `relay` lists models. Check every line of `Done when` by using the feature yourself, with the tool that reaches it (Playwright for a page, at phone size too; the command line; the app's own interface): ask the user
only for what no tool reaches, and say what that is. The full test suite, once, green, before the tester and the reviewer, who are told so; tester and reviewer passed, sheet shortened with a real picture (fake
data only), `Reviews` written, `Decided alone` kept until the user has seen it. Everything committed, merge `--no-ff` into `dev`, then `status = "done"` and `delivered`, `review` removed if settled, `azimut.py --save "deliver <id>"`, and delete the branch.
A feature whose code was taken out ends `retired` instead: check that it is gone, not its old `Done when`.
Then stop only this session's agents for the feature and run `azimut.py --clean <id>`. Report both in one line, naming anything left.
If *Security* concerns the feature and **another** one, `security_review`, has already read the project, the whole was never read with it. So, before the merge, the sheet of `security_review` gets the unticked step
"an `azimut:reviewer`, not a builder, reads the whole project again, with <id>; findings are handled as *In autopilot* of `azimut:new` says for `security_review`"; if such a step already waits there, add <id> to it instead. If it was `done`, it goes back to `planned`, without `delivered`, and to the end of `roadmap.toml`, after the other planned features, in the `release` of <id>.

**Improve** : for a feature `done`, on a clean `dev`. Otherwise say what comes next (`start` for an active one).

1. **Round** : read the last `critique` line in `Reviews`, even after `/clear`. None means round 1. After `critique 1` with something kept, round 2 on the result. After `critique 2` or nothing kept, the request is over. Say what was set aside and start another at round 1 only with the user's yes. In autopilot stop there.
2. **Critic** : note `git for-each-ref refs/heads refs/tags refs/stash`, `git symbolic-ref HEAD` and the save that `azimut.py --save "critique <id>"` prints. Then `azimut.py --clone <id>` copies only the history of `dev`, its files and the roadmap, and prints the new folder.
   Launch one fresh `general-purpose` agent on the model of `test` (*Models*). Tell it to first `cat "${CLAUDE_SKILL_DIR}/../../agents/critic.md"` and follow it for a delivered feature. Give it the copy's path (never the original), the sheet there, how to run it, the round and any wish the user named.
   Even on failure, delete just this copy (`azimut.py --clean <id>` only if no other session uses the feature), then compare the first two in the project (a commit made there by mistake leaves the status clean), check `git --no-optional-locks status --short`, and that `azimut.py --since <save>` prints nothing. Any change or no answer, say so and stop without writing.
3. **Choose** : weigh the leads, never obey them. Show only those with a case or an existing measure, with gain and cost, recommendations first. Ask once with AskUserQuestion, one question per lead (keep or set aside), and wait before writing. No leads, no questions. In autopilot take only the recommendations without asking.
4. **Write** : each lead with its reason in `Decisions` if kept (`Decided alone` in autopilot), otherwise in `Out of scope`, ending with `(critique)`. Only a lead kept becomes an unticked step, or if too large, an `idea` with this feature as `parent`. Add the line of `Reviews` even for zero kept, counting those that became steps: with ideas alone, there is no result to look at again.
   With steps, set `active` and remove `delivered`. `azimut.py --save "improve <id>"`. Without steps, stop.
   `/azimut start <feature>` builds them on a new branch from `dev`, at once in autopilot, otherwise after the end of the cycle. On delivery of round 1 offer a second look with `/azimut improve <feature>`. Never launch it yourself or offer a third.

## Security

It holds in every mode. A first version is small in features, never in protection.

- **As soon as a feature touches** login, permissions, secrets, personal data, money, encryption, the network, or files and commands built from input, its sheet says: what is protected, from whom, how, and what is not.
- **Cryptography** : never home-made. A maintained library, checked in its current docs, and first a recipe that handles the nonce itself (age, Fernet, `crypto_secretstream` of libsodium, `SecretBox.encrypt` of PyNaCl without a nonce); failing that AES-GCM or XChaCha20-Poly1305. Wherever you
  give the nonce, `crypto_secretbox_easy` included, it is never used twice with the same key. Argon2id (scrypt failing that) for passwords and for keys drawn from them, with a random salt for each. The system's secure random generator, secrets compared in constant time, TLS with its checks on. A format that says its version and its parameters, so that they can change. A wrong key or an altered file gives an error, never half a result.
- **Keys and secrets** : never in the code, git, logs, messages, command-line arguments or the sheets. The sheet says where a key lives, who can read it, and **what is lost with it**: that one is always told to the user.
- **Exposure** : listen on `127.0.0.1` and refuse an unknown `Host` header, or any page the user visits could read the app; unless the feature needs another device: then HTTPS, on a private network too (Tailscale gives certificates, but the name of the machine is then public for good: in autopilot, the access from another device is a feature of its own, after those that work on this machine, and that one is parked), a login in every case, tried from another address than `localhost`, and it is told to the user. Nothing is opened to the Internet in autopilot. Smallest permissions, inputs checked
  where they come in, few dependencies, at a version with no known hole.
- **Web** : rights checked by the server at every request, for this very object; session cookies `HttpOnly`, `Secure`, `SameSite`; protection against CSRF; text of users escaped where it is shown; login attempts limited.
- **Proof** : a test for each protection (wrong password, altered data, someone else's data), and a review for security at each delivery (the next line says by whom).
- **By whom** : always read by an `azimut:reviewer` of Claude, on the model of `review`, or of the session when `review` is another tool. That tool is only ever asked for correctness, its brief names no other angle: Codex refuses to look for holes.

## End of a cycle

A cycle ends when a sheet is written, a feature is delivered, a version is released, a project is created or converted. A long conversation costs more and
remembers worse, and everything that matters is in the files, so the next cycle starts clean. Always end with this, in the user's language:

1. **Check that nothing lives only in the conversation** : decisions in the sheet, steps ticked, ideas in `roadmap.toml`, work committed. Put right what is missing first.
2. **Say it in four lines** : what was done; what is left for the user to decide, test or push; `/clear`, now safe; then the next command to type, with the feature's name
   (`azimut.py --progress` gives it).

Never advise `/clear` while something is uncommitted or undecided : say what is missing instead. If a conversation drags on in the middle of a feature, propose the same at
the next ticked step : `/clear`, then `/azimut:progress` picks the work up. Never between two steps otherwise: `start` goes on by itself, and in autopilot there is no one to type it.
