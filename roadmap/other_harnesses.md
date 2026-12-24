## Flow

1. In a terminal: `codex plugin marketplace add alferann/azimut`, then `codex plugin add azimut@azimut`. At the next session, Codex asks to trust the hook of Azimut.
2. In a project that follows Azimut, I type `$azimut:progress`. Codex says where things stand and gives the next command in its own form, `$azimut:azimut start <feature>`.
3. It builds, tests, commits and merges like Claude Code, with the same files and the same rules.
4. Claude Code runs out of quota in the middle of a feature: I open Codex in the same folder, `$azimut:progress`, and it goes on at the next step. The other way round works too.

## Done when

- Installed in Codex from the repository, the five skills run on a project without Claude Code on the machine.
- A session of Codex is told the settings of `azimut.toml`, after a compaction too. Without the hook (not trusted), the skills read them by themselves.
- Every command that Codex gives can be typed as it is in Codex. Claude Code still gives `/azimut ...`.
- A feature with two steps, the first built in Claude Code and the second in Codex, is delivered; the same in the other order.
- `review = "other high"` has Codex review in a session of Claude Code, and Claude in a session of Codex.
- From Codex, a feature that touches *Security* is not merged without a review by Claude; the user is told what it waits for.
- `$azimut:azimut auto` commits without a question once the rule is in place. Without it, it stops before writing anything and shows the rule to add.
- No file of a skill is over 24,000 bytes, a test says so. In Claude Code, nothing changes for the user.

## Decisions

- **Codex first, Antigravity in its own feature** : Codex runs the plugin almost as it is; Antigravity needs its own agents and hook. Both need the first step.
- **One method, a thin layer for Codex** (Codex) : the skills, the agents' files and `azimut.py` are shared. `skills/azimut/codex.md`, read first when the harness is Codex, only says what differs: `${CLAUDE_SKILL_DIR}` is the folder of the `SKILL.md` being read; how to ask, to launch an agent, to name a command.
- **`SKILL.md` cut into short files** : the choices, the models and the autopilot are read only when they serve. It weighs 49 KB; Antigravity loads the first 24,000 bytes of a skill, and every session of Claude Code pays for all of it.
- **Four files, and *Files to read* in `SKILL.md`** : `subagents.md` (*Agents*; `agents.md` would be `AGENTS.md` on a disk that ignores case), `models.md`, `choices.md`, `autopilot.md`. The sections keep their names, a table says before what each file is read. Building or delivering asks for the first two, a small feature too: the exceptions for security and the `TMPDIR` that serves after Codex are there. How the autopilot is turned on and who reviews for security stay in `SKILL.md`, always loaded.
- **`<azimut>` in the commands of `models.md`** : Claude Code replaces `${CLAUDE_SKILL_DIR}` only in a `SKILL.md` it loads. It is filled by hand like `<folder>` and `<project>`, with the folder of the file just read, so Codex needs nothing more there. Left as it is or empty, `test -s` stops the command before the other tool starts.
- **A manifest and a hook file for Codex** (`.codex-plugin/plugin.json`) : it reads the ones of Claude Code, but its hook must say that it runs in Codex. An option given by the caller, not a guess from the environment: a tool started by another one inherits its variables. Same version in both manifests, checked by a test.
- **`--harness codex`, in every call of `azimut.py`** : in `hooks/codex.json`, and `codex.md` asks for it. The commands it prints, `--json` and the pages included, are then in the form of Codex; without it, nothing changes. The files of the project keep `/azimut`, both read them.
- **One line at the top of each `SKILL.md` sends Codex to `codex.md`** : Codex gives the model the folder of a skill, not `${CLAUDE_SKILL_DIR}`, so the path is written from there.
- **From Codex, `CLAUDE.md` is not renamed** (Codex) : that rename checks what Claude Code would read. A project that only has a `CLAUDE.md`: Codex is told to read it.
- **The agents of Azimut are subagents that read `agents/<name>.md`** : a plugin brings no named agent to Codex. They start without the conversation (`fork_turns="none"`), with the model and the effort asked for. Codex gives no read-only subagent (Codex): for the critic and the reviewer the brief says it, and `git status` and the branches are compared before and after.
- **A question waits for its answer** : with the question tool of Codex when it is there, otherwise in the chat, ending the turn. No answer is never the recommended option, except in autopilot.
- **A Claude model named in `azimut.toml` is called when Claude Code is installed** (answer of the user) : otherwise the role goes to the session and `Reviews` says so. Set aside: always the session; settings for each harness, two sets to keep up.
- **`other`, a model** : `"other high"` is the tool that is not the session, for any role and in `relay`. It becomes the recommended review: `codex high` would have Codex review itself in Codex. A project that has answered keeps its answer and is not asked again.
- **`--json --harness` gives the tool behind `other`** : `codex high` in Claude Code, `claude high` in Codex, where `claude` is its default model. The page keeps `other high`, what was answered; `Reviews` names the real tool, or two would be counted as one.
- **A model of the session's own tool**, in `relay` or a role, runs as a subagent: no Codex inside Codex.
- **Handing over** : a step ticked by Codex ends with `(codex)`. Files not committed, or a pass of the relay still `started`, that this session did not write may belong to another one still open: outside autopilot, ask before finishing or undoing them. A session of Codex that the user opened is trusted like one of Claude Code: no snapshot of what git ignores, unlike when Codex is called.
- **A relay taken up in the other tool** : the number of a line says which model of the list it stands for, since `other` changes its name with the tool. The snapshot of Claude Code is read where it is, in `~/.cache`; Codex may not delete it, nor write in `.codex/`.
- **The forms of git at the top of `codex.md`, for every session** : with the rule in place, a real model, in a session that cannot ask, still wrote `git add <file>`, and `git merge` after a `git log` in the same call. All of it stayed in the sandbox, and it stopped there. The line that sends to `codex.md` says why it matters: a small Claude, played as the model of Codex to prepare the trial, skipped it.
- **Autopilot in Codex if commits go through** (answer of the user) : checked at the start with a real write in git, undone at once. Set aside: no autopilot in Codex for now.
- **The check is a commit with an impossible date** : git locks its index for writing, stops at the date, before the hooks of a commit, and removes the lock. No commit can come out of it, even interrupted, in an empty repository, in a worktree or with files not committed. The other commands of the rule follow it with `&&` and never run: Codex keeps the whole call in its sandbox when one part has no rule, so a rule copied in part shows at the start. `push` is not in it: without its two lines, `dev` just stays on this machine.
- **In autopilot, Codex never asks to leave its sandbox** : in its window, the request would wait for ever. A command passes by a rule or not at all.
- **`codex_autopilot.md`, a file of its own** : read only in autopilot, and by the subagents that commit, for the forms that the rule lets through.
- **What the rule does not open is done otherwise** : `reset --hard` by `git checkout -f -B`, `revert` by a patch applied backwards, `rm` by deleting then `git add`. No `git fetch`: a `git push --dry-run` tells at the start that `origin` is ahead, and the autopilot stops there. No worktree. The user installs the commit-msg hook.
- **A new project needs no rule when Codex is opened in the folder above it** : its sandbox only protects the `.git` of the folder where it was opened. Opened in the empty folder itself, `git init` is refused: the autopilot stops and says what to type.
- **The page is written elsewhere when `~/.cache` is refused** : the sandbox of Codex forbids it and `azimut.py` ends in a traceback. It then goes to a new temporary folder, and its path is given. Only a try at writing tells: the folder may exist and be refused.

Security:

- **The review for security stays with Claude** (Codex) (answer of the user) : Codex refuses to look for holes. From Codex, Claude is called; if it does not answer, the feature is built and tested but waits, parked in autopilot. Set aside: a Codex reviewer, whose soft answer could pass for a real one; asking the user each time.
- **Claude called from Codex never runs a command** : `claude -p --restricted --strict-mcp-config --disable-slash-commands --no-session-persistence --tools "Read,Grep,Glob"`, with `env -i`, in a copy of the last commit made as for `agy`, the diff beside it. The copy and the patch keep git's objects in their own folder: `.git` is read-only in Codex. The folders that the copy leaves out (`.agents`...) are given beside it as text, or a review for security would pass code it never saw. To build or improve, `Edit` and `Write` are added and only a patch comes back, read first. It cannot be the tester. The user is told that the code goes to Anthropic.
- **The user adds the rule, never Azimut** : Codex keeps `.git` read-only and asks for each commit. Azimut shows the lines for `~/.codex/rules/azimut.rules`: `git add --`, `commit -m`, `checkout`, `merge` with the four options used, `branch -d --`, and `push origin dev --` for the autopilot, with its `--dry-run`, nothing else of git. Two lines `host_executable` give the real paths of `git` and `env`: Codex applies a rule on `git` to any path that ends with that name, a script `./git` in the project included. After that last `--` no option can be added, neither a forced push nor `--receive-pack`, which runs a program. Set aside: `forbidden` rules, which only see the words right after the beginning, one more option in between is enough to pass; the same file in `.codex/rules/` of the project, narrower and read once Codex trusts the project, but it shows in `git status` and a commit would hand it to whoever clones. For Claude, the rule holds the whole start of the command, its protections included: a call without them asks.
- **The command of Claude is plain words, its protections first, the free text after `--`** : Codex only compares such a command with its rules, and what follows a prefix is free: `--tools Bash` added at the end would undo the rest. So the model and the effort are always written, and can be listed in the rule; the brief is a file that Claude reads.
- **The rule of Claude is for reading only** : it cannot hold the folder the command starts from, which is all that Claude may read, and write when it builds. Reading, that adds little to what Codex reads already, but it goes to Anthropic. With `Edit` and `Write`, Claude started from the home folder would write there, outside the sandbox of Codex. So building or improving asks each time, and in autopilot, where nobody answers, that role or pass is *Not answering* at once, without a call: the session builds, the pass is left out. The same for agy, which has no rule.
- **Not protected** : what a rule allows runs outside the sandbox of Codex, the git hooks of the project included, in any folder of the machine. Tried: a hook that Codex writes in a repository it has just made runs outside too, so the rule stops slips, not a Codex that wants out. The hooks that a project keeps among its files (husky) are within its reach too, and run at each ordinary commit. What follows each beginning is free: `--no-verify` or `--amend` after a message, another branch or a forced one (`+dev`) after `push origin dev --`. The user is told all of it beside the rule, and to protect `main` and `dev` where the repository is hosted. A project from someone else is not one to open these rules on; the README says it.

## Edge cases

- Claude Code installed but signed out or out of quota: *Not answering*, as for any tool.
- Codex in read-only: `progress` works, `start` says at once that it cannot write.
- The two plugins at different versions: a key that the older one does not know stays in the file, as today.
- Tried on Codex 0.180: the plugin installs as it is; `progress` finds its script and answers; `git commit` fails in the sandbox and passes with the rule, with `approval_policy = "never"`; the output of the hook reaches the model, from the plugin itself too: at the start and after `/compact`, once trusted in the window that Codex opens by itself; not trusted, it is skipped and `$azimut:progress` reads the settings alone. An update of the plugin asks for that trust again, even when the hook has not changed. Tried on Claude Code 2.1.358: the call above reads files and has no command.
- A command that the sandbox refuses may pass without the user: `codex exec` had its own automatic reviewer allow the writing of the commit-msg hook in `.git`. The autopilot asks for nothing, so it never comes to that.
- Only plain words are compared with a rule: with `HEAD~1`, `'\''`, a variable, a pipe or `cd`, the command stays in the sandbox. Codex refuses `rm -f` and `rm -rf`, or asks in its window: `rm -r`.
- Tried in the real Codex 0.180, its model replaced by a script, the plugin installed and the rule as it is shown: under `never`, a small feature goes from `start` to the push of `dev` (a local `origin`), its step committed by a subagent; without the rule, the check refuses and nothing is written in git. In the window that asks (`on-request`), the check and a commit pass with the rule, are refused without it, and no question comes either way. With the rule, Claude reading gets out of the sandbox, Claude building does not (a fake `claude`).
- Tried with the real Claude, on a fake project with hooks, permissions, an MCP server and a `CLAUDE.md` that imports a file from outside: it signs in with `env -i`, reads the copy and `given`, has no command and no MCP server; reading, searching and writing outside are refused, `.claude/`, `.git/` and `.vscode/` too when it builds; no hook ran, no `CLAUDE.md` or `AGENTS.md` was loaded. The copy is made inside the sandbox of Codex.
- Tried in the real Codex, its model replaced by a script that costs no quota, `approval_policy = "never"`: with the rule, Claude runs outside the sandbox and its review comes back; without it, it waits for the network without a word, hence the first call that only says hello. A real model of Codex was asked once and refused: such a session is told never to ask for more rights, so `codex.md` has it run the command as it is.
- Tried with the real models, on a fake project of two features of two steps, with the rule, under `never`: `hello` begun in Claude Code and delivered in Codex, `bye` begun in Codex and delivered in Claude Code (`gpt-6-luna` and Sonnet, low effort). A first session of Codex had built its step without being able to commit it, hence the forms of git above; Claude Code, opened on what it had left, asked whether it was still at work and touched nothing. The same for a pass still `started`.
- Tried from a terminal: `marketplace add` and `plugin add` from GitHub; `marketplace upgrade` alone also updates the plugin installed (GitHub replaced by a local repository). `/hooks` shows the hook.
- Not tried: a real model of Codex in autopilot, or calling Claude; a push to a real host; macOS (the quota of Codex was nearly used up).

## Steps

One after the other: they share `SKILL.md` and `azimut.py`.

- [x] Cut `SKILL.md` into files under 24,000 bytes, with the test, nothing changed in what they say
- [x] The plugin of Codex: manifest, hook, `codex.md`, commands in its form, page outside `~/.cache`, settings read without the hook
- [x] `other`, and Claude called from Codex to review, criticize, build and improve
- [x] Autopilot in Codex: the check at the start, the rule to add
- [x] Hand over a feature between Claude Code and Codex, both ways, on a trial project; `README.md` and `README.fr.md`

## Out of scope

- Antigravity: `antigravity`. The buttons of Paseo in the form of Codex: `paseo_codex`.

## Where in the code

- `skills/azimut/SKILL.md` : *Files to read*; beside it `choices.md`, `subagents.md`, `models.md`, `autopilot.md`; `skills/*/SKILL.md` : `${CLAUDE_SKILL_DIR}`, `AskUserQuestion`
- `skills/azimut/codex.md` : what differs in Codex, the command of Claude; its copy and its patch are those of agy in `models.md`; `codex_autopilot.md` : the check, the forms of git, the rule; `.codex-plugin/plugin.json`, `hooks/codex.json`
- `skills/azimut/azimut.py` : `typed` (the form of a command), `start_session`, `point_to_claude`, `cache_folder`, `move_instructions`, `read_models`, `read_relay`, `resolve_settings` (`other`); `common.js` : `copier`; `skills/azimut/choices.toml` : `models`
- `hooks/hooks.json`, `.claude-plugin/`, `agents/*.md`; `README.md`, `README.fr.md` : *In Codex*
- `skills/azimut/test_azimut.py` : `check_harness`, `check_skill_files` (size, files and sections named), `check_codex`, `check_agy`, `check_claude`, `check_other`, `check_codex_rule` (the rule shown, against what the method types), `check_codex_commit` (the check, in each state of a repository), `check_handed_over` (a step ticked in Codex)

## Reviews

- discussion, codex/gpt-6.3-astra medium: 7 points, 7 kept
- relay 2, codex/gpt-6.3-astra high left out (out of credits)
- relay 3, agy/gemini-4-neon high: 5 changes, 5 kept
- security, claude-opus-5-6: 3 reported, 3 true
- security, claude-opus-5-6, second reading: 1 reported, 1 true
