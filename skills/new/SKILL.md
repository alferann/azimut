---
name: new
description: Start a project from nothing with the Azimut method, from the idea to a repository with its roadmap, git rules and a first running skeleton. Use when the user wants to create, start or initialize a new project or repository. For a project that already has code or planning files, use azimut:convert.
argument-hint: "[the idea, in a few words]"
---

# Azimut : new

In Codex, first read `../azimut/codex.md`, in Antigravity `../azimut/antigravity.md`, from the folder of this file, and wait for its text before any command: it says what is done otherwise there; without it, commits and agents are lost.

From an idea to a repository where the first feature can start, in one conversation. The formats and the git rules are in
`${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`, read it first; when an agent is worth it, in `${CLAUDE_SKILL_DIR}/../azimut/subagents.md`. The user's own instructions (`~/.claude/CLAUDE.md`, `AGENTS.md`) say where projects live and how they are named.

## In autopilot

With `/azimut auto <description>`, nobody answers and the description is the brief. The same steps, without their questions, for an MVP: the fewest features that make the description true from one end to the other.

- **Begin with a mark** , drawn from the words of the description, whatever its spaces, quotes and capitals. Write the description as it was given in a file of a new folder (`mktemp -d`), **with the Write tool, never inside a shell command**: a line of it could be run.
  Then always this command, and delete that folder:

```bash
python3 -c 'import hashlib,re,sys,unicodedata as u; print("azimut-mvp-" + hashlib.sha256(" ".join(re.findall(r"[\w+#]+", u.normalize("NFC", sys.stdin.read()).lower())).encode()).hexdigest()[:12])' < "<file>"
```

  Look for it in the `AGENTS.md` of this folder, then of the folders where projects live. Found: go on there; until its skeleton is committed, what is not committed in it is yours, then rule 1 of *Autopilot* holds. Otherwise create the folder now, never one that already
  holds something, with `git init -b main` and an `AGENTS.md` whose last line is the mark, committed on `main` before anything else, then `dev`. That line stays for good. No remote repository.
- Step 2 : answer yourself, as the person who wrote the description would. Name who it is for, and what is sensitive (*Security* in `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`). Skip the ideas they did not mention.
- Step 3 : the base you would recommend, the one with the fewest pieces.
- Step 4 : two to six features, all `planned`, in order, each with a sheet. No `idea`: the autopilot would build it. What you leave out goes in `Out of scope` of the first sheet, one line each.
  Commit it with step 5, not before: the skeleton runs, `roadmap.toml` and the sheets are written, the hook is installed (it needs that file), then the commit. Otherwise `--next` would start a feature on nothing.
- What you chose for the whole project (name, base, storage, hosting, protection, the choices of Azimut, written as *Autopilot* says) goes in `Decided alone` of the first sheet. Each feature has, in its own sheet, a line there that says why it exists.
- The last feature is always `security_review`, on the whole project and not on a diff, since a hole often lies between two features. Its sheet begins with one unticked step, "read the whole project", and says how it goes, for whoever takes it up after an interruption:
  1. an `azimut:reviewer`, not a builder, reads the whole project for security;
  2. each finding becomes an unticked step of this sheet, on `dev`, in the commit that ticks "read the whole project" there and not on the branch (`docs(roadmap): findings of security_review`), then `dev` is merged into the branch, before the first one is settled. With a remote, `dev` is pushed: until every fix is merged into `dev`, the whole sheet, decisions included, names the place, never how to exploit it.
     The details are written before that commit in `security_findings.md`, at the root of the project, once `git check-ignore` says that git ignores it (a line of `.gitignore`, on `dev` first: from step 5, or in the commit of the findings); the brief of the builder and of the reviewer gives that file.
     An entry goes once its fix is on `dev`, the file with the last one. Lost with a worktree: the reviewer reads the place again before it is fixed;
  3. a builder for each, then the reviewer once more on the findings.
- Step 6 : no `/clear`. Go on with *Autopilot* in `${CLAUDE_SKILL_DIR}/../azimut/autopilot.md` until `--next` says nothing is left.

## Steps

1. **Listen** : take the idea in the user's words. Look for a note they already have about it and for what already exists, theirs or
   others': say so plainly if a tool already does the job.
2. **Frame it** with AskUserQuestion, two rounds at most, skipping what is already known : who uses it and when; what the first version must
   change for them; what it must not become; what is sensitive (data, money, public exposure); where it runs. Then propose three to five ideas the user
   did not mention, with what each costs.
3. **Choose the base** : language, framework, storage, tests, hosting. One recommendation with its reasons, the fewest pieces possible, versions checked in
   the current docs, one researcher per open question if there are several. The user confirms : it is the hardest choice to undo.
4. **Draw the roadmap** : the parts the user thinks in, then the features in order, the first one small and usable from end to end, the rest as `idea`. Show
   the list, adjust, then write `roadmap.toml` and the first feature's sheet.
5. **Lay the ground**, after the user's go : the folder, `git init` with `main` and `dev`, `.gitignore` (secrets, `security_findings.md`, and Claude's files if the user keeps them out), a short
   `AGENTS.md` (context, constraints, how to run and test, what is sensitive, "Method: Azimut, see /azimut", and the line on `azimut.toml` given at the top of `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`), the skeleton with one passing test and one command that runs everything.
   `azimut.toml` too: ask now every choice of `${CLAUDE_SKILL_DIR}/../azimut/choices.toml` that is not `optional`, the option with `recommended = true` shown as the recommended one, as *Choices* of `${CLAUDE_SKILL_DIR}/../azimut/choices.md` says; those without options are `"seen"` without a word, nothing changed for a new project. The answers come before the first commit, and a go on the rest is not one of them. Nothing to write: no file.
   Every instruction lives in `AGENTS.md`, which Codex and Antigravity read as it is. A pointer of one line sends Claude Code to it: `CLAUDE.md` with `@AGENTS.md` (read even when a `CLAUDE.md` in a folder above would hide `AGENTS.md`). Nothing else ever goes in it.
   First commit on `main` as `chore: ...`, `dev` from it, then `azimut.py --hook`. A remote repository only if the user asks.
6. **Finish** : `azimut.py --check`, open the page. Then close the cycle as `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md` says (*End of a cycle*) : `/clear`, then
   `/azimut:discuss <first feature>`.
