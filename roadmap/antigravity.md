Azimut installs in Antigravity as a plugin, from the same repository, and runs a project there with the same files, the same rules and the same commands: `/azimut:progress`, `/azimut start <feature>`. A feature begun in another tool goes on at its next step, and the other way round. Antigravity asks before each command. The autopilot works in a session that the user opens with rules, `agy --settings '<rules>'`, saved nowhere; without them it stops before writing anything and shows that command. The review for security goes to Claude, on a copy, and nothing is merged without it. For the three tools, `azimut.py` now makes that copy and the patch that comes back, and `GEMINI.md` is no longer created.

## Decisions

- **A thin layer, as for Codex** : `skills/azimut/antigravity.md` says only what is done otherwise, `antigravity_autopilot.md` what holds in autopilot. One line at the top of each `SKILL.md` sends there.
- **A manifest of its own, `.antigravity-plugin/plugin.json`** : made for repositories that serve several tools. The plugin then loads as it is instead of being converted, and its hook must be `hooks.json` at the root, which Claude Code and Codex do not read. Same version in the three manifests, checked by a test.
- **`--harness antigravity`** : in the hook and in every call of `azimut.py`. The hook runs from the folder of the plugin: the project is the `cwd` of its standard input, and the answer is `{"injectSteps": [{"systemMessage": {"systemMessage": "..."}}]}`. Tried: the model quotes the settings it was given.
- **A folder that Antigravity does not name is no project** : without an absolute `cwd`, the hook says nothing. The folder it runs from is the plugin, which has a `roadmap.toml` and an `azimut.toml` of its own: they would be given to every project.
- **A `CLAUDE.md` alone is told, as in Codex** : Antigravity reads `AGENTS.md` and `GEMINI.md` only. Never renamed from there.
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
- **It asks nothing of older projects** : in `asks_nothing` of `choices.toml`. One more tool to open them with, and their `GEMINI.md` still works.
- **Autopilot, with rules for one session** (answer of the user) : `--settings` is never saved, so nothing stays open, unlike the rule of Codex. Tried: the listed commands pass, in a subagent too, one that is not listed is refused, and the settings of the user do not change. Set aside: rules in `settings.json`, open in every project.
- **What the rules open** : the forms of git of `codex_autopilot.md`, git that reads, `azimut.py`, the command of the tests, the folder of the copies, and the whole line of Claude. Never `command(*)`, `command(git)` nor `--dangerously-skip-permissions`.
- **The user opens that session, never Azimut** : it shows the command and says beside it that these commands run without a sandbox where there is none, with the rights of the user, the tests of code just written included, and that what follows each beginning is free (`--no-verify`, a forced push).
- **`git rm -- <files>` added to the forms of Codex** : there is no other way to delete a file there, `rm` having no rule. It only takes files that git has.
- **The copies in `~/.cache/azimut_copies/`** : `write_file` takes a whole folder, never a pattern, and `~/.cache` holds what other tools run. They stay there after a run, and the user is told: a rule on `rm -r` would let through any folder written after the first.
- **Claude, a rule on the whole line with its `cd`** : the name of the copy changes each time, so the rule is a regular expression, which agy compares with the whole line as soon as it sets `HOME`. Checked at the start with a folder that does not exist: nothing is sent.
- **The command of the tests** : shown alone too, with where it was read, the user changes it if it is not theirs. Never one that runs whatever follows it (`bash`, `python3 -c`).
- **`agentMode` and `artifactReviewPolicy` for that session too** : otherwise each file written, or a plan, waits for a yes.
- **A no ends the turn, a yes hides that the rules are missing** : in a window the check is asked for, not refused. The user is told before it to answer no, then to write `rules`.
- **No `/azimut auto <description>` there** : the rules name the tests of the project, which does not exist yet. `/azimut:new` first.
- **`GEMINI.md` is no longer created** : Antigravity read `AGENTS.md` in a project without it. Those that exist stay, see `gemini_pointer`.
- **Handing over** : a step built there ends with `(antigravity)`; the rest as `codex.md` says.
- **The last trials are made without the user** : the builder drives the real `agy` in a terminal, on a throwaway project with a fake `origin`, and answers its questions as a user would (answered by the user). A medium feature went from `start` to its merge; in autopilot, a feature that needs the review for security went to `dev` without a question, read twice by Claude.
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
- security, claude-opus-5-6 high: 2 reported, 2 true
- security, claude-opus-5-6 high: 0 reported, 0 true
