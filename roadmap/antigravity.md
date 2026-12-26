## Flow

1. `agy plugin install https://github.com/alferann/azimut`, then `agy` in a project. The session is told the settings of the project, as in Claude Code.
2. `/azimut:progress`, `/azimut start <feature>`, `/azimut:discuss <feature>`: the same commands. A feature begun in another tool goes on at its next step.
3. Antigravity asks before each command. The user says yes, or "always in this conversation" for a kind of command.
4. `/azimut auto` without the rules stops before writing anything, and shows the command that opens a session with them: `agy --settings '<rules>'`. Closed, that session leaves nothing open.
5. What needs the review for security goes to Claude, on a copy. No answer: built, tested, not merged, and said.

## Done when

- Installed for real with `agy plugin install`, a medium feature goes from `start` to its merge without Claude Code building anything, commits included.
- `agy plugin validate` finds no error, and Claude Code and Codex see the same skills, agents and hooks as before.
- In a session opened with the rules, `/azimut auto <feature>` builds, tests, commits and merges without a question, a feature reviewed by Claude for security included. Without them, it stops with nothing written.
- The copy for `agy` or Claude, and the patch that comes back, are made by `azimut.py`, from the three tools, with every protection the shell had, each one tested.
- Azimut no longer creates `GEMINI.md`.

## Decisions

- **A thin layer, as for Codex** : `skills/azimut/antigravity.md` says only what is done otherwise, `antigravity_autopilot.md` what holds in autopilot. One line at the top of each `SKILL.md` sends there.
- **A manifest of its own, `.antigravity-plugin/plugin.json`** : made for repositories that serve several tools. The plugin then loads as it is instead of being converted, and its hook must be `hooks.json` at the root, which Claude Code and Codex do not read. Same version in the three manifests, checked by a test.
- **`--harness antigravity`** : in the hook and in every call of `azimut.py`. The hook runs from the folder of the plugin: the project is the `cwd` of its standard input, and the answer is `{"injectSteps": [{"systemMessage": {"systemMessage": "..."}}]}`. Tried: the model quotes the settings it was given.
- **A folder that Antigravity does not name is no project** : without an absolute `cwd`, the hook says nothing. The folder it runs from is the plugin, which has a `roadmap.toml` and an `azimut.toml` of its own: they would be given to every project.
- **A `CLAUDE.md` alone is told, as in Codex** : Antigravity reads `AGENTS.md` and `GEMINI.md` only. Never renamed from there.
- **A hook with nothing to say prints nothing** : tried, Antigravity logs no error.
- **The commands keep the form of Claude Code** : `/azimut:progress` and `/progress` both reach the skill, so `typed` changes nothing.
- **Agents defined on the spot** : `define_subagent`, whose instructions say to read `agents/<name>.md` whole, `EnableWriteTools` for the builder, the improver and the tester only. The named agents of the plugin cannot serve: without `tools` they only get reading, and with the names of Claude Code they do not start.
- **The named agents are hidden from Antigravity** : `subagent: false` and `mainAgent: false` in `agents/*.md`, and `tools` written as a list, `[Read, Grep, Glob]`. Tried: gone from Antigravity, no error left, and the critic of Claude Code still has these three tools only, the reviewer the same ones as before.
- **Critic and reviewer have no command** : so nothing they do can write. What git would say (log and diff of the branch) is given to them in a file, in the folder of artifacts of the conversation: read there without a question, while `.git/` and the rest of the disk ask. They have no search either, only the reading of a file: the list of files (`git ls-files`) goes with it.
- **Outside autopilot, only the main conversation runs commands** : in a subagent, the question of permission ends by itself after 60 seconds and the command is lost (seen in the trial). Subagents write files; the main conversation runs the tests and commits. One that needs a command names it, and gets what it printed by `send_message`, with its context kept: tried with the tester.
- **One builder at a time** : they cannot commit, and two in the same folder would mix their files.
- **Models** : `session` and `agy` alone are a subagent on the model of the session. `agy/<model>` goes through the command of *Models*, since a subagent only takes a tier (`flash`, `pro`) and no effort. An effort that cannot be applied is said once.
- **`other` is Claude, and so is the review for security** (answer of the user) : as from Codex. Set aside: Codex as `other`, two tools to have; Gemini reading its own code.
- **The copy and the patch made by `azimut.py`** (idea kept by the user) : `--copy <id>` and `--patch <folder>` replace the two shell blocks of `models.md`, for the three tools. The shell uses `$(...)`, which no rule of Antigravity lets through by its beginning. Same limits: no `.git`, no live link, none of the folders where agy finds hooks, what was left out given as text, git's objects outside the project.
- **A repository of its own for git, each time** : `--copy` and `--patch` make a new one, deleted at the end, that only reads the objects of the project. The shell ran git in the project, option after option against its settings; `core.fsmonitor`, a filter of `.git/info/attributes`, `log.showSignature` and the hook `post-index-change` still got through. Now no setting of the project, of the user nor of the environment counts, except what git ignores. A `.gitignore` changed in the copy changes that too: what it lets back is in the patch, which is read whole.
- **Nothing in the folder is trusted at the return** : the tool may have written there. It only keeps the hash of the commit (`base`, checked), and git starts from it again; a `patch` that is a link is removed, not followed.
- **What the script takes** : `<id>` is a feature of `roadmap.toml`, `<folder>` one made by `--copy`. `dev` is the most advanced of the local one and `origin/dev`, as on the pages. The copy goes in `~/.cache` or, refused there, in the temporary folder: `codex.md` no longer sets `XDG_CACHE_HOME`.
- **The command of Claude goes from `codex.md` to `models.md`** : two tools use it now. Each layer only says how it gets out. The rule on the review for security went with it, the same for both.
- **It asks nothing of older projects** : in `asks_nothing` of `choices.toml`. One more tool to open them with, and their `GEMINI.md` still works.
- **Autopilot, with rules for one session** (answer of the user) : `--settings` is never saved, so nothing stays open, unlike the rule of Codex. Tried: the listed commands pass, in a subagent too, one that is not listed is refused, and the settings of the user do not change. Set aside: rules in `settings.json`, open in every project.
- **What the rules open** : the forms of git of `codex_autopilot.md`, git that reads, `azimut.py`, the command of the tests, the folder of the copies, and the whole line of Claude. Never `command(*)`, `command(git)` nor `--dangerously-skip-permissions`.
- **The user opens that session, never Azimut** : it shows the command and says beside it that these commands run without a sandbox where there is none, with the rights of the user, the tests of code just written included, and that what follows each beginning is free (`--no-verify`, a forced push).
- **The check at the start is the one of Codex** : a commit with an impossible date, then the other forms. Tried: refused without the rules, nothing written.
- **The rules, as built** : a table of forms, the one of `codex_autopilot.md` and a few more, and a rule for each. Tried with agy 1.6.4: every part of a line joined with `&&`, `;`, `|` or `&` needs its own rule, `./git` is not `git`, and `git -c`, `*`, `$(...)` are asked for. Two small features went from `/azimut auto` to `dev` pushed in a window, without a question: builder, relay and tester as subagents, a review by Claude.
- **`git rm -- <files>` added to the forms of Codex** : there is no other way to delete a file there, `rm` having no rule. It only takes files that git has.
- **The copies in `~/.cache/azimut_copies/`** : `write_file` takes a whole folder, never a pattern, and `~/.cache` holds what other tools run. They stay there after a run, and the user is told: a rule on `rm -r` would let through any folder written after the first.
- **Claude, a rule on the whole line with its `cd`** : the name of the copy changes each time, so the rule is a regular expression, which agy compares with the whole line as soon as it sets `HOME`. Checked at the start with a folder that does not exist: nothing is sent.
- **The command of the tests** : shown alone too, with where it was read, the user changes it if it is not theirs. Never one that runs whatever follows it (`bash`, `python3 -c`).
- **`tr` around the rules** : the window of agy cuts long lines, and a line break inside a rule is no JSON. An apostrophe is written `\u0027`, or it would close the quotes of the shell.
- **`agentMode` and `artifactReviewPolicy` for that session too** : otherwise each file written, or a plan, waits for a yes.
- **A no ends the turn, a yes hides that the rules are missing** : in a window the check is asked for, not refused. The user is told before it to answer no, then to write `rules`.
- **No `/azimut auto <description>` there** : the rules name the tests of the project, which does not exist yet. `/azimut:new` first.
- **What nobody can start is said** : only the command of the tests runs the project. No server nor browser in autopilot: a test proves it, or it is said at the end.
- **The file is named in the table of `SKILL.md`** : named in `antigravity.md` and `autopilot.md` only, it was not read before the first command, which then waited for a yes (seen twice).
- **`GEMINI.md` is no longer created** : Antigravity read `AGENTS.md` in a project without it. Those that exist stay, see `gemini_pointer`.
- **Handing over** : a step built there ends with `(antigravity)`; the rest as `codex.md` says.
- **The last trials are made without the user** : the builder drives the real `agy` in a terminal, on a throwaway project with a fake `origin`, and answers its questions as a user would (answered by the user)
- **Its file is read before any command, not with it** : the first line of each `SKILL.md` says so. Seen twice: both asked for in the same message, the command joined five others, without `--harness`. Tried after the change: one command per call from the first.
- **"Step was canceled" is no refusal** : `antigravity.md` says so. Seen six times: `rm`, `cp` or `mv`, let through by a yes, ran and came back as canceled. Taken for a no, the first feature stopped halfway; told so, the next one looked and went on.

## Edge cases

- **No sandbox** : on this machine AppArmor forbids it, and the mode `auto` is then not offered. Where it exists, commands pass in the sandbox, without network: never tried, say so in the README.
- **A Google account of a company** can refuse commands whatever the rules: said, and stopped, never a way around.
- **The settings of the user** : the `allow` rules of the session take the place of theirs, `deny` and `ask` are kept, and win (seen the other way round, with a session that only gives `deny`: the settings of the user were not touched).
- **Rules** : a command with `$(...)`, a heredoc, or that sets `HOME` or `PATH` only passes when the rule is its whole line. So briefs are written with the file tool, and the command of Claude is a rule of its own, for one model and one effort.
- **A folder opened for the first time in a session with rules** : the answer to the question of trust is saved in the settings of the user, the rules are not (tried).
- **After a compaction** no hook runs: `antigravity.md` asks to read `azimut.toml` again.
- **Many questions outside autopilot** : 44 and 99 for the two medium features tried, all answered yes. "Always allow" covers a command of `python3` only as it is, so each try of the project asks. And it did not last: in one conversation, `git commit` was asked for seven times out of eight. Cause not found, a short conversation kept it.
- Headless (`agy -p`), a refused command ends the answer with code 0: not a way to run the autopilot.
- **The copy** : a submodule is an empty folder in it, and what a tool writes there does not come back. In a clone made without all its objects (`--filter`), what is missing is not fetched, whatever remote the project names (it could be a command): an error, no copy.
- **The files of the plugin, once installed** : read without a question, in the main conversation and in a subagent, without `--add-dir` nor a rule (tried, with another file outside the project that did ask, and was lost after 60 seconds in the subagent). `/tmp` does not ask either.
- **Installed from a folder**, `agy` copies all of it, `node_modules` and `.git` included (268 MB here): install from a clean copy.
- **Not tried** : the installation from GitHub, which needs this version there; a compaction; a `deny` rule of the user during an autopilot; a machine with a sandbox; a pass of the relay by `agy/<model>` that changes something (the two that ran found nothing to change).

## Steps

One after the other: they share `azimut.py`, its tests or the same texts.

- [x] `--copy` and `--patch` in `azimut.py`; `models.md` and `codex.md` use them; the tests of the shell blocks, hostile projects included, now on the script
- [x] The manifest, `hooks.json`, `--harness antigravity` (hook, `other`, the name of the tool on the pages), the headers of `agents/*.md`
- [x] Installed for real, see whether reading the files of the plugin asks; then `antigravity.md`, the line of each `SKILL.md`, no more `GEMINI.md`, *In Antigravity* in both README
- [x] `antigravity_autopilot.md`: the check, the rules, what is said beside them; a test that the rules cover what the method types, and nothing more
- [x] In a terminal, on a throwaway project: a medium feature up to its merge, then the autopilot with a feature that needs the review for security

## Out of scope

- The Antigravity app, its IDE extensions and its agents in the cloud: only `agy` is tried.
- The marketplace of Google, `/swarm`, `/boost`, the tiers of models for simple steps (`cheaper_steps`).
- Kept as ideas: `agy_launch`, `gemini_pointer`, `tools_table`.

## Where in the code

- `skills/azimut/azimut.py` : `HARNESSES`, `OTHER`, `start_session`, `resolve_settings`, `cache_folder`; `make_copy` (`azimut_copies`), `make_patch`, `git_apart` (`--copy`, `--patch`); `skills/azimut/common.js` : `tool`
- `skills/azimut/models.md` : *agy*, which calls `--copy` and `--patch`, *Claude from another tool*, its command and the review for security; `codex.md`, `antigravity.md` : *Claude*, *Agents*; `codex_autopilot.md` : *Check*, *Commands*
- `skills/azimut/antigravity_autopilot.md` : *Check*, *Commands*, *The rules*; `skills/azimut/SKILL.md` : *Files to read*
- `README.md`, `README.fr.md` : *In Antigravity*; the pointers to `AGENTS.md` in `skills/azimut/SKILL.md` (*Git*), `skills/new/SKILL.md`, `skills/convert/SKILL.md`
- `hooks.json` and `.antigravity-plugin/` (Antigravity), `hooks/`, `.claude-plugin/`, `.codex-plugin/`, `agents/*.md`; `azimut.py` : `read_workspace`, the folder given to the hook
- `skills/azimut/test_azimut.py` : `check_harness`, `check_antigravity` (manifest, hook, broken input), `check_agents` (headers), `check_skill_files`, `check_agy`, `check_copy` (hostile projects), `check_claude`, `check_codex_rule`, `check_antigravity_rules`, `check_handed_over` (a step marked with its tool)
- Documentation of Antigravity: `https://antigravity.google/docs/<page>.md` (`build-plugins`, `hooks`, `permissions`, `subagents`)

## Reviews

- discussion, codex/gpt-6.3-astra medium left out (out of credits)
- relay 2, codex/gpt-6.3-astra high: 2 changes, 2 kept
- relay 3, agy/gemini-4-neon high left out (no answer in ten minutes)
- security, claude-opus-5-6 high: 3 reported, 3 true
