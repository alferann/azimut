---
name: new
description: Start a project from nothing with the Azimut method, from the idea to a repository with its roadmap, git rules, an architecture the user has said yes to and a first running skeleton. Use when the user wants to create, start or initialize a new project or repository. For a project that already has code or planning files, use azimut:convert.
argument-hint: "[the idea, in a few words]"
---

# Azimut : new

In Codex, first read `../azimut/codex.md`, in Antigravity `../azimut/antigravity.md`, from the folder of this file, and wait for its text before any command: it says what is done otherwise there; without it, commits and agents are lost.

From an idea to a repository where the first feature can start, in one conversation. The formats and the git rules are in
`${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`, read it first; when an agent is worth it, in `${CLAUDE_SKILL_DIR}/../azimut/subagents.md`. The user's own instructions (`~/.claude/CLAUDE.md`, `AGENTS.md`) say where projects live and how they are named.

## In autopilot

With `/azimut auto <description>`, the description is the brief. The same steps, for an MVP: the fewest features that make the description true from one end to the other. Their questions become a single discussion, in step 5; after its yes, nothing more is asked to the end.

- **Begin with a mark** , drawn from the words of the description, whatever its spaces, quotes and capitals. Write the description as it was given in a file of a new folder (`mktemp -d`), **with the Write tool, never inside a shell command**: a line of it could be run.
  Then always this command, and delete that folder:

```bash
python3 -c 'import hashlib,re,sys,unicodedata as u; print("azimut-mvp-" + hashlib.sha256(" ".join(re.findall(r"[\w+#]+", u.normalize("NFC", sys.stdin.read()).lower())).encode()).hexdigest()[:12])' < "<file>"
```

  Look for it in the `AGENTS.md` of this folder, then of the folders where projects live. Found: go on there, at the first thing below that is not done, the discussion included; what is settled stays. Until its skeleton is committed, what is not committed in it is yours, then rule 1 of *Autopilot* holds. Otherwise create the folder now, never one that already
  holds something, with `git init -b main`, a `.gitignore` with the lines of step 4 and an `AGENTS.md` whose last line is the mark, committed on `main` before anything else, then `dev`. That line stays for good. No remote repository.
- Step 2 : answer yourself, as the person who wrote the description would. Name who it is for, and what is sensitive (*Security* in `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`). Skip the ideas they did not mention.
- Step 3 : two to six features, all `planned`, in order, each with a sheet that says why it exists. No `idea`: the autopilot would build it. A point of `To decide` is asked in step 5. What you leave out goes in `Out of scope` of the first sheet, one line each. One `[[release]]`, `0.1`, has them all, `security_review` included.
- Step 4 : take the recommended option of each choice of Azimut, `azimut.toml` still unwritten: the opponent of step 5 is the first model of that `relay`, at the effort of that `discuss`, though `settings.discuss` is still null.
- Step 5 : *From the draft to the yes*, with **the only discussion** in place of its point 3:
  1. AskUserQuestion, two rounds of four questions at most, the choices that are hard to undo first. Login, exposure and sensitive data are always among them, however obvious the answer; so are the releases, with their goals and features.
  2. All the rest is listed with its recommended option: the other choices, the small ones, those of Azimut with the company that receives the code. The yes to the whole, asked alone, covers this list too: it writes `Chosen` and `Settled` everywhere, and `azimut.toml`. What the user saw goes in `Decisions` of the sheets, ending with `(answered by the user)`; `Decided alone` keeps what they did not see.
  3. **Nobody there** (`claude -p`, AskUserQuestion missing or in error, no answer) : no yes, so nothing is built, and a recommended option is not one. Stop with the architecture ready and saved. Your last message gives the page, the questions with the option you recommend, and how to go on, in a session where someone answers: this folder, then `/azimut auto <the same description>`.
- The last feature is always `security_review`, on the whole project and not on a diff, since a hole often lies between two features. Its sheet begins with one unticked step, "read the whole project", and says how it goes, for whoever takes it up after an interruption:
  1. an `azimut:reviewer`, not a builder, reads the whole project for security;
  2. "read the whole project" is ticked, and each finding becomes an unticked step of this sheet, with its place and the case that shows it, never the value of a secret found there. The sheet stays on this disk; a commit does not: its message says what is protected now, never how to attack what is not fixed yet;
  3. a builder for each, then the reviewer once more on the findings.
- Step 7 : put every sheet right, then no `/clear`. Go on with *Autopilot* in `${CLAUDE_SKILL_DIR}/../azimut/autopilot.md` until `--next` says nothing is left.

## Steps

1. **Listen** : take the idea in the user's words. Look for a note they already have about it and for what already exists, theirs or
   others' (**Research** in `${CLAUDE_SKILL_DIR}/../azimut/subagents.md`, kept for the first sheet): say so plainly if a tool already does the job.
2. **Frame it** with AskUserQuestion, two rounds at most, skipping what is already known : who uses it and when; what the first version must
   change for them; what it must not become; what is sensitive (data, money, public exposure); where it runs. Then propose three to five ideas the user
   did not mention, with what each costs.
3. **Draw the roadmap** : the parts the user thinks in, then the features in order, the first one small and usable from end to end, the rest as `idea`,
   then the first releases (`[[release]]`): the goal of each and its features, the first one as small as what is already useful. Show the list, adjust.
4. **Lay the ground**, after the user's go, **with nothing that runs** : no code, no dependency, no skeleton before the yes of step 5. The hook lets a `chore:` through, so this one is on you.
   The folder, `git init -b main`, then the `.gitignore` before anything it must keep out. It has the secrets, Claude's files if the user keeps them out, and always these three lines, which keep the roadmap on this disk:

```
/roadmap.toml
/roadmap/
/azimut.toml
```

   Then a short `AGENTS.md` (context, constraints, what is sensitive, "Method: Azimut, see /azimut", and the line on `azimut.toml` given at the top of `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md`).
   Every instruction lives in it, and Codex and Antigravity read it as it is. A pointer of one line sends Claude Code to it: `CLAUDE.md` with `@AGENTS.md` (read even when a `CLAUDE.md` in a folder above would hide `AGENTS.md`). Nothing else ever goes in it.
   First commit on `main` as `chore: ...`, `dev` from it. Then `roadmap.toml`, with `architecture = "draft"` above the first `[[area]]`, and the first feature's sheet: what the user can try in `Done when`, what was settled in `Decisions`, what was found in `Research`, and in `To decide` only what a builder could not do without. Outside autopilot set its status as in 7. Then `azimut.py --hook` and `azimut.py --save "new project"`.
   Last, `azimut.toml`, since the opponent of step 5 is one of its models: ask its choices now, as *Choices* in `${CLAUDE_SKILL_DIR}/../azimut/choices.md` says.
5. **Settle the architecture** : *From the draft to the yes* in `${CLAUDE_SKILL_DIR}/../azimut/architecture.md`. It is the hardest thing to undo.
6. **The skeleton**, once `roadmap.toml` says `approved` : on `dev`, what was chosen and nothing more, versions checked in the current docs, one passing test and one command that runs everything. `AGENTS.md` gets the stack, its limits, how to run and test. One commit, `chore: ...`. A remote repository only if the user asks.
7. **Finish** : put the first sheet right where the architecture changed or settled something. Remove the points settled from `To decide`. With one left, the feature is `idea`, otherwise `planned`. Then `azimut.py --save "first sheet"`, `azimut.py --check`, open the page and close the cycle as `${CLAUDE_SKILL_DIR}/../azimut/SKILL.md` says (*End of a cycle*).
   Next: `/azimut start <first feature>`, just discussed. With a point left, `/azimut:discuss <first feature>`, for that point only. Stopped before the yes of step 5, `/azimut:progress`.
