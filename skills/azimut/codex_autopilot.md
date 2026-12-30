# Autopilot in Codex

Part of the Azimut method, for Codex only, read after `autopilot.md`: all of it holds, and this file says what is done otherwise. A subagent that commits is told in its brief to read *Commands* here, `<azimut>/codex_autopilot.md`, with the real path, and nothing else of it: *Check* is for the main conversation alone.

Codex keeps `.git` read-only, and nobody is there to say yes. A command gets out of its sandbox by a rule that the user wrote, or it does not get out. So **never set `sandbox_permissions` in autopilot**, whatever the session allows: in a window, that request waits for ever.

## Check

Before the autopilot writes anything, `start`, `deliver` and `improve` in autopilot included, run this from the project, as it is and alone in its call:

```bash
git commit -m check --date=azimut-check && git add -- azimut-check && git checkout -h && git merge --no-edit -h && git branch -d -- azimut-check
```

It commits nothing: git locks its index for writing, stops at a date that is none, before the hooks of a commit, and removes its lock. What follows never runs. It is there because one part without a rule keeps the whole call in the sandbox. Its last line says:

- **the date `azimut-check`** : commits go through, go on. In a session that is read-only, stop all the same: the rule opens git, not the files.
- **not a git repository** : *New project* below, or stop.
- **`index.lock` with "File exists"**, or a conflict: another git is at work or left something. Say so and stop.
- **anything else**, "Read-only file system" most often: the rule is missing. Stop, nothing written, and show the user *The rule*.

**New project** (`auto <description>`, no repository yet) : the first thing written is the repository, `git init -b main "<its new folder>"`, then the check from there. A folder below the one where Codex was opened needs no rule. Refused: nothing is written, stop. Codex was opened in the empty folder itself, or projects live elsewhere. The user types `git init -b main` in that folder, or opens Codex in the folder above it, then gives the same command again. A folder that only holds a `.git` without a commit counts as empty.
At the end, show *The rule*: the next session, opened in the project itself, needs it.

## Commands

These forms are the only ones the rule lets through, chained with `&&` between themselves or alone in the call. No `cd` (the `workdir` of the tool), no `git -C` or `-c`, no variable, pipe or redirection, and outside quotes no `~` nor `*`: a commit is named by its hash, never `HEAD~1`. A message goes between single quotes; with an apostrophe, between double quotes, and then without `$`, backtick, backslash nor double quote.
"Read-only file system" once the check has passed: the form is wrong, not the rule. Write it as here, once; refused again, park.

| For | Command |
| --- | --- |
| add, a deleted file too (no `git rm`) | `git add -- <files>` |
| commit | `git commit -m '<subject>' -m '<body, on several lines>'` |
| change branch, bring a file | `git checkout -b <branch> dev`, `git checkout <branch>`, `git checkout <branch> -- <file>` |
| merge | `git merge --no-edit dev`, `git merge --no-ff --no-edit <branch>`, `git merge --ff-only origin/dev`, `git merge --abort` |
| delete a merged branch | `git branch -d -- <branch>` |
| push | `git push --dry-run origin dev --`, `git push origin dev --` |
| `git reset --hard <hash>`, to undo a pass | `git checkout -f -B <branch> <hash>`, on that branch only |
| `git revert <hash>` | `git diff --binary <hash> <hash of its parent> \| git apply`, then add and commit `Revert <hash>` |
| `git stash -u` | none, and nothing in its place: park the feature, leave the files and stop there, or they would follow to the next branch |

- **No `git fetch`** : no rule opens it. At the start, with a remote: `git merge --ff-only origin/dev` when the last fetch already brought something, then `git push --dry-run origin dev --`, which sends nothing. Rejected: `origin` has commits that are not here. Stop, and ask the user to type `git fetch origin dev`, then the same command. No answer after a minute, no network or no access: go on, push nothing, and say so at the end. A push refused later is left, and said.
- **No worktree** : the builders come one after the other on the branch. Codex opened in a worktree cannot write in the roadmap, which is in the main folder: say so and stop.
- **No save** : the history of the roadmap is in `.git`, and no rule opens it to `azimut.py`, which says so at each call, `--save` included: go on, the next session that can write saves. Without the save of `start`, the improver takes every decision for the user's. In place of `--since` and `--put-back`, copy `roadmap.toml`, `roadmap/` and `azimut.toml` into a new folder (`azimut.py <project> --folder <id> roadmap`) before, compare with `diff -r` after, and copy back what must be.
- **The hooks** : `azimut.py --hook` is refused in the project where Codex was opened. Keep to the git rules by yourself, and give the user that command at the end if `--check` asks for it.
- **`rm -f` and `rm -rf`** : Codex refuses them, or asks, even in the middle of a longer command. Write `rm -r`, in the commands of the method too.
- **The network**, an installation included, is closed. What cannot do without it is parked.

**Other tools** : called as `codex.md` says for a session that may not ask, "Say only: hello" first. Only Claude reading has a rule, to review or to judge a sheet. To build or improve, Claude would ask each time; so would agy and any other tool: in autopilot they are *Not answering* at once, without a call, and `Reviews` says why. When Claude does not answer, a feature that needs the review for security is parked.

## The rule

Azimut never writes this file, nor suggests it to Codex in a request (`prefix_rule`): only the user opens the sandbox. Show them these lines, for `~/.codex/rules/azimut.rules` (a new file; `$CODEX_HOME/rules/` if they set it), `<home>` and `<bin>` filled in as `models.md` says, `<git>` and `<env>` with what `command -v git` and `command -v env` print; one of them in the project, in a temporary folder or anywhere Codex can write is not the real one: show no rule, and say why. Without Claude Code on the machine, leave the last rule out. The rule counts from the next session: they close this one, then give the same command again.

```python
host_executable(name="git", paths=["<git>"])
host_executable(name="env", paths=["<env>"])
prefix_rule(pattern=["git", "add", "--"], decision="allow")
prefix_rule(pattern=["git", "commit", "-m"], decision="allow")
prefix_rule(pattern=["git", "checkout"], decision="allow")
prefix_rule(pattern=["git", "merge", ["--no-ff", "--no-edit", "--ff-only", "--abort"]], decision="allow")
prefix_rule(pattern=["git", "branch", "-d", "--"], decision="allow")
prefix_rule(pattern=["git", "push", "--dry-run", "origin", "dev", "--"], decision="allow")
prefix_rule(pattern=["git", "push", "origin", "dev", "--"], decision="allow")
prefix_rule(
    pattern=[
        "env", "-i", "HOME=<home>", "PATH=<bin>:/usr/local/bin:/usr/bin:/bin", "LANG=C.UTF-8", "timeout", "590",
        "claude", "-p", "--restricted", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence",
        "--tools", "Read,Grep,Glob", "--add-dir", "../given",
        "--model", ["default", "opus", "sonnet", "haiku", "fable"],
        "--effort", ["low", "medium", "high", "xhigh", "max"], "--",
    ],
    decision="allow",
)
```

Say this beside it, in the user's language, and leave nothing out:

- **It opens the sandbox for good, in every folder** : these commands run with your rights, without a question, in every session of Codex, not only in this project nor only in autopilot. Remove the file to close it again.
- **It stops slips, not a Codex that wants out** : git runs the hooks of a repository, and Codex can write some in a repository it makes itself. A text it reads could ask for that.
- **The hooks of a project run outside too, at each ordinary commit** : those kept among its files (husky, `core.hooksPath`) can be changed by Codex, and one that runs the tests runs the code that Codex has just written, with your rights. Keep these lines for projects whose files you trust.
- **The first two lines count** : without them, a rule on `git` lets out any program of that name, a script `./git` in the project included. They do not check a plain `git`, which is the first one of the `PATH`: start Codex without a folder of the project in it (an activated `.venv`, `node_modules/.bin`), or a `git` put there would still get out. If git moves, correct its path.
- **What follows each beginning is free** : `--no-verify` or `--amend` after a commit message, another branch or a forced one (`+dev`) after `dev --`. Azimut never does it, nothing in the rule prevents it. Protect `main`, and `dev` against forced pushes, where the repository is hosted.
- **Claude** : it runs no command and writes nothing, but reads the folder it is started from, whichever it is, and what it reads goes to Anthropic.
- Without the two lines of `push`, all the rest works and `dev` stays on this machine. Without the last rule, what needs the review for security waits.
