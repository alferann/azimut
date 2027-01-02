# Autopilot in Antigravity

Part of the Azimut method, for Antigravity only, read after `autopilot.md` and `antigravity.md`: all of them hold, and this file says what is done otherwise. An agent that runs commands is told in its brief to read *Commands* here, `<azimut>/antigravity_autopilot.md`, with the real path, and nothing else of it.

Antigravity asks before a command that no rule lets through, and in a window that question waits for ever. So the autopilot only runs in a session that the user opened with *The rules*, and **types nothing they do not list**: before each command, look for its form in *Commands*. No `echo`, `ls`, `cat`, `mkdir`, nor any other command of your own: the file tools do that.

## Check

The first command of the autopilot, before it writes anything, `start`, `deliver` and `improve` in autopilot included. Tell the user: "If Antigravity asks for the next command, answer no, then write `rules`: this session was opened without them, and I will show you how to open one that has them." A no ends your turn, and a yes would hide that they are missing. Then run this from the project, alone in its call, with the real path, and `<tests>` as *The rules* says (no tests: without that part):

```bash
git commit -m check --date=azimut-check && git add -- azimut-check && git rm -- azimut-check && git checkout -h && git merge --no-edit -h && git branch -d -- azimut-check && git apply -h && python3 "<azimut>/azimut.py" . --next --harness antigravity && <tests>
```

It commits nothing: git stops at a date that is none, before the hooks of a commit, and what follows never runs. It is there because one part without a rule has the whole line asked for. The answer says:

- **the date `azimut-check`** : the rules are there. Then the one of Claude, when it is installed: its command (*Commands*) with `<copies>/check/copy` as its folder. "No such file": go on, nothing was sent. Refused: say that what needs Claude will wait, and go on without it.
- **not a git repository** : stop. For a new project (`auto <description>`) too: the rules name its tests, which do not exist yet. The user creates it with `/azimut:new`, then `/azimut auto` builds it. The same for one whose architecture is still a draft: `/azimut:progress` settles it, outside autopilot.
- **`index.lock` with "File exists"**, or a conflict: another git is at work or left something. Say so and stop.
- **refused** (`rules` from the user, "permission denied"), or anything else: stop, nothing written, and show the user *The rules*.

## Commands

The table of *Commands* in `codex_autopilot.md` and its line *No `git fetch`* hold here, word for word: read these two, not the rest of that section. Besides them, only what follows, joined with `&&` or alone in the call. A command with `$(...)`, a backtick outside single quotes, a heredoc, `*`, `git -c` or `git -C`, or that sets `HOME` or `PATH`, is asked for whatever the rules.
**Refused** : the form is wrong, or a rule of the user forbids it. Write it as here, once; refused again, park. Never another way to the same thing.

| For | Command |
| --- | --- |
| git that reads | `git status`, `git log`, `git diff`, `git show`, `git ls-files`, `git rev-parse`, `git check-ignore`, `git for-each-ref`; the branch: `git rev-parse --abbrev-ref HEAD` |
| `azimut.py` | `python3 "<azimut>/azimut.py" <what the method says> --harness antigravity` |
| the tests | `<tests>`, then what you add to it; in a copy: `cd "<folder>/copy" && <tests>` |
| delete a file of the project | `git rm -- <files>` |
| `git reset --hard`, then the new files of a pass | `git add -- <those files, by name>`, then `git checkout -f -B <branch> <hash>`; a file that git ignores would stop the first: it stays and is named |

- **Files** : written with the file tool, in the project, in the folder of artifacts of the conversation, or in a folder made by `--copy` or `--folder`; never with `cat`, `>` nor `mktemp`. No `rm` either: these folders stay until `--clean <id>`, at the delivery; say at the end which features not delivered still have some.
- **Agents** : the builder, the improver and the tester run these commands, and the first two commit, as their files say. In an agent, a question ends by itself after a minute and counts as refused.
  For the critic and the reviewer, git writes the file itself: `git ls-files > "<file>"`, `git log --output="<file>" dev..`, `git diff --output="<file>" dev...`.
- **Trying the feature** : what `<tests>` can run. Starting the project, a browser, an installation, the network have no rule: prove it with a test instead, and say at the end what nobody tried. What cannot do without them is parked.
- **Claude** : only to read (`review`, `discuss`), on the model and effort of its rule, its command as *Models* writes it, after `cd "<folder>/copy" && `. `<folder>/given/brief.md` is written with the file tool: the file of the agent, whole, then the brief. Claude on another model or effort, or to build or improve, `codex`, `agy/<model>` and any other tool are *Not answering* at once, without a call, and `Reviews` says why. When Claude does not answer, a feature that needs the review for security is parked.
- **Improve** : the critic works in a folder made by `--copy <id>` from `dev`, not in a clone, with `git log --output="<folder>/given/log.txt" dev` for the history. Before and after it, compare `git for-each-ref`, `git rev-parse --abbrev-ref HEAD` and `git status --short`, and the roadmap with `--save` and `--since` as *Improve* says.
- **No worktree** : the builders come one after the other on the branch. Antigravity opened in a worktree asks before writing in the roadmap, which is in the main folder: say so and stop.

## The rules

Azimut never opens this session nor writes these rules in a file: only the user does. Show them this command, filled in, to type in a terminal, in the project. They close this session, then give the same command of Azimut again in the new one.

```bash
agy --settings "$(printf %s '{
  "agentMode": "accept-edits",
  "artifactReviewPolicy": "always-proceed",
  "permissions": {"allow": [
    "command(<tests>)",
    "command(python3 \"<azimut>/azimut.py\")",
    "command(git status)",
    "command(git log)",
    "command(git diff)",
    "command(git show)",
    "command(git ls-files)",
    "command(git rev-parse)",
    "command(git check-ignore)",
    "command(git for-each-ref)",
    "command(git add --)",
    "command(git rm --)",
    "command(git commit -m)",
    "command(git checkout)",
    "command(git merge --no-ff)",
    "command(git merge --no-edit)",
    "command(git merge --ff-only)",
    "command(git merge --abort)",
    "command(git branch -d --)",
    "command(git apply)",
    "command(git push --dry-run origin dev --)",
    "command(git push origin dev --)",
    "write_file(<copies>)",
    "command(regex:cd \"<copies>/[a-z0-9_]+/copy\" && env -i HOME=\"<home>\" PATH=\"<bin>:/usr/local/bin:/usr/bin:/bin\" LANG=C[.]UTF-8 timeout 590 claude -p --restricted --strict-mcp-config --disable-slash-commands --no-session-persistence --tools \"Read,Grep,Glob\" --add-dir [.][.]/given --model <model> --effort <effort> -- \"Read [.][.]/given/brief[.]md whole and do what it says\")"
  ]}
}' | tr -s '[:space:]' ' ')"
```

- **Nothing else changes**, `tr` included: it takes out the line breaks that a terminal adds in the middle of a long line, once copied.
- **`<tests>`** : the command of the tests that `AGENTS.md` gives, whole. That file may come from someone else, and the user is the one who decides: write the command alone, on a line above, say where you read it, and ask them to put their own there if it is not the one they know. Several, or parts joined with `&&`: a line for each. None: no line, and say that nothing will be tested.
  Never fill in one with anything but letters, digits, spaces and `. _ / = @ % + , -`, nor one that runs whatever follows it: a shell or an interpreter alone or with `-c` or `-e`, `env`, `sudo`, `xargs`, `npx` alone. Say why, and leave the line out.
- **`<home>`, `<bin>`** : as *Models* says. **`<copies>`** : `azimut_copies` in `$XDG_CACHE_HOME`, or in `<home>/.cache` when it is empty, links followed. `echo "$HOME"; command -v claude; cd "${XDG_CACHE_HOME:-$HOME/.cache}" && pwd -P` says all three, in one question: the user is there. **`<model>`, `<effort>`** : those of the review for security (*Models*).
  Without Claude Code on the machine, leave the last line out.
- **Quotes** : the shell reads this command first. An apostrophe in a path is written `\u0027`, never as it is: it would close the quotes, and the shell would run the rest. A path with a double quote, a `$`, a backtick, a backslash or a line break: show no command, and say why. In the last line only, each `.` of a path is written `[.]`; a path with anything but letters, digits and `/ . _ -`: leave that line out.

Say this beside it, in the user's language, and leave nothing out:

- **For this session only** : nothing is saved, and once it is closed nothing stays open. Until then, whatever you ask it, these commands run without a question, and it writes the files of the project and goes on after a plan without asking.
- **No sandbox where the machine has none** : these commands run with your rights. The tests run the code that Antigravity has just written, and so can a git hook of the project at each commit.
- **It stops slips, not an Antigravity that wants out** : a text it reads could ask for that. Open it only in a project whose files you trust.
- **What follows each beginning is free** : `--no-verify` or `--amend` after a commit message, another branch or a forced one (`+dev`) after `dev --`, `git checkout` that throws away what is not committed, `git diff --output=` that writes a file anywhere, anything after the command of the tests. Azimut never does it, nothing in the rules prevents it. Protect `main`, and `dev` against forced pushes, where the repository is hosted.
- **Your own settings** : your `deny` and `ask` rules still win, and `strict` asks for everything: what they stop, the autopilot parks. Your `allow` rules do not count in that session.
- **`git`, `python3` and the others are the first ones of your `PATH`** : start `agy` without a folder of the project in it (an activated `.venv`, `node_modules/.bin`).
- **Claude** : it runs no command and writes nothing, but what it reads, a copy of the project, goes to Anthropic.
- Without the two lines of `push`, all the rest works and `dev` stays on this machine. Without the last line, what needs the review for security waits.
