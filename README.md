<img src="assets/logo.svg" alt="Azimut logo: a branch leaving the main line, and the angle between them" width="96">

# Azimut

**English** · [Français](README.fr.md)

A light way to run a project with [Claude Code](https://claude.com/claude-code), [Codex](https://github.com/openai/codex) or [Antigravity](https://antigravity.google): one roadmap file, one short sheet per feature, and git for
everything that has a date. From that, you get a page that shows where the project stands, what comes next and what each version brought.

Made for people who work alone on several projects and want a frame without the paperwork. (An *azimuth* is the direction to follow, measured from where you stand.)

![Overview of a project](docs/overview.webp)

## Install

At the prompt of a Claude Code session:

```text
/plugin install azimut --marketplace alferann/azimut
```

In Codex, from a terminal; at the next session, it asks you to trust the hook of Azimut:

```bash
codex plugin marketplace add alferann/azimut
codex plugin add azimut@azimut
```

In Antigravity, from a terminal:

```bash
agy plugin install https://github.com/alferann/azimut
```

You need git and Python 3.11 or later, nothing else. Tested on Linux only so far, with Codex 0.180 and Antigravity CLI 1.6.4. What changes there is in [In Codex](#in-codex) and [In Antigravity](#in-antigravity).

With [Paseo](https://paseo.sh) (0.21.5 or later), the page is also a tab next to your agents. On each machine that runs a Paseo daemon:

```bash
paseo plugin install github:alferann/azimut:paseo
```

Like every Paseo plugin, it runs without a sandbox, with your rights. This one only reads your projects, those Paseo knows on that machine. It needs git and Python on that machine too.

Paseo keeps its own copy of Azimut: updating the plugin of Claude Code leaves it as it is. Azimut tells you when the tab is behind; then, on that machine:

```bash
paseo plugin update azimut
```

If your agents test in a browser, give [Playwright MCP](https://github.com/microsoft/playwright-mcp) a dedicated folder outside your projects for snapshots, logs and unnamed screenshots. Above 200 MB, it deletes the oldest files there, including those in subfolders. For a new Claude Code setup, run this in a terminal.

```bash
claude mcp add playwright -s user -- npx -y @playwright/mcp --output-dir "$HOME/.cache/playwright-mcp-output" --output-max-size 209715200
```

If you already use Playwright MCP, in any tool, set `--output-dir` and `--output-max-size` in its existing arguments. Write the full path in settings. Named screenshots still go to the project root, where the agent that took them deletes them.

## Commands

| Command | What it does |
| --- | --- |
| `/azimut` | Opens the project's page and says what is active, next and to review |
| `/azimut:progress` | Says where you are in a few lines and gives the next command, without opening a page |
| `/azimut architecture` | Shows the choices that shape the project: what else was possible, the cost, the weak points. Draws them from the code if they were never written |
| `/azimut all` | Opens the page of all your projects |
| `/azimut idea <text>` | Notes an idea |
| `/azimut lang <en\|fr>` | Sets the language of the interface |
| `/azimut theme <neon\|graphite>` | Sets the look of the pages |
| `/azimut start <feature>` | Builds a feature step by step, tries it, reviews it and merges it into `dev` |
| `/azimut auto [feature]` | The same without asking you anything, then goes on with the next features |
| `/azimut auto <description>` | Where there is no project yet: creates it, settles its architecture with you in one discussion, then builds its first version alone |
| `/azimut autopilot <on\|off>` | Makes that the rule on this machine |
| `/azimut choices` | Settles what an update of Azimut leaves you to choose for this project, and shows or changes its settings |
| `/azimut deliver <feature>`, `release <x.y>` | Delivers a feature already built, then a version, through git |
| `/azimut improve <feature>` | A critic suggests changes to a delivered feature. You pick what to build. Autopilot builds the recommendations |
| `/azimut:discuss <feature>` | Digs into a feature before it is built, and brings ideas you had not thought of |
| `/azimut:new` | Starts a project from nothing, its architecture settled with you before any code |
| `/azimut:convert` | Moves an existing project onto the method, with or without GSD planning files, or takes a roadmap already committed out of git |

No need to remember the name of a feature: a few words are enough, and its sheet shows the command to copy.

Each cycle (a feature discussed or delivered, a version released) ends the same way: Claude checks that everything is written and committed, tells you to `/clear`, and gives the
next command. `/azimut:progress` then picks the work up where it stopped, from the files alone.

## The architecture first

A new project has no code before you have seen its whole architecture and said yes to it. The page shows a drawing, then a table for each choice that shapes the project (language, storage, hosting, login, outside services): the options side by side, for, against, cost a month with its source, what it depends on, how hard it is to leave. Another model attacks it first, and its serious objections are shown with their answers. You settle the choices one by one, then the whole; until then, a hook refuses the code.

Then comes a skeleton that runs, and `/azimut start` on the first feature: it was just discussed, so it is not discussed again. If a point of it is still open, `/azimut:discuss` settles that point only.

Later, a feature that brings another database, a paid service, or another way to log in stops until you have settled that choice, in every project. The others stay as they are. In autopilot, that feature waits for you and the next one goes on.

**In a project already there**, `/azimut architecture` draws it from the code, with its weak points in plain words. It changes nothing in the code and blocks nothing: a weak point becomes a feature only if you want it.

## Autopilot

`/azimut start` only stops for a decision that is missing. `/azimut auto` does not stop: it takes the features in the order of the roadmap, one planned release after the other, discusses with itself the ones that are not ready, and leaves
you a question in the sheet when it really needs you, before going on with the next one. It merges into `dev` and pushes `dev`, nothing else: `main`, tags and deployments wait for you.

**From a description to an MVP.** `/azimut auto a shopping list sorted by aisle` creates the project and draws the smallest roadmap that makes the description true, then stops once, for one short discussion: the choices that shape the project, its releases, and your yes to the whole. After it, everything is built without another question. What goes beyond is listed, not built.

When you come back, `/azimut:progress` takes you through it one feature at a time: what it does, what was decided without you and why, what was set aside, and you keep, change or drop. The same command goes on after an interruption.

Small in features, never in protection: login, secrets, personal data, money and encryption follow the same rules in every mode (no home-made cryptography, a test for each protection, a reviewer for security), and real keys or
real money always wait for you. It is a careful first version, not an audit: have one made before you trust it with anything serious.

To have it on all the time: `/azimut autopilot on` for a machine, such as a server, or `autopilot = true` in `azimut.toml` for a project (`false` protects one; at the top of `roadmap.toml`, its old place, it still works). Azimut does not change the permissions
of Claude Code: to leave it alone for hours, start the session in a mode that does not ask, on a machine where you accept that.

**One file of instructions.** A project that follows Azimut gives its instructions to agents in `AGENTS.md`, which every harness reads. Codex and Antigravity read it as it is; `CLAUDE.md` has a single line that points to it, so that Claude Code reads it in every case. A `GEMINI.md` made by an earlier version stays, and still works. If a `CLAUDE.md` still holds instructions, it is renamed at the start of a session, in a commit of its own, then replaced by that line, and you are told
before your first message. Nothing is renamed when Claude Code would then not read it (before 2.1.277, or with a `CLAUDE.md` in a folder above and the default settings): the message says what to change.

**New in Azimut.** When an update brings something to choose, the page of each project that has not answered says so in a box: what happens if you do nothing, what the recommended option changes. `/azimut choices` asks you the questions and
writes the answers in the project's `azimut.toml`, which Claude is given at the start of each session. Each project answers for itself, and works as before until it does. In autopilot, Claude takes the recommended option and you go over it in the review.

The **Commands** button at the top of every page lists them, with the one to type now; a click copies it.

## In Codex

The method and the files are the same, so you can change tools in the middle of a feature, when one runs out of quota for instance: open the other in the same folder, ask where things stand, and it goes on at the next step. A step built in Codex is marked `(codex)` in the sheet.
If files are not committed, the session that takes over asks whether the other one is still at work before it touches them.

Commands start with `$azimut:` there: `/azimut:progress` is typed `$azimut:progress`, `/azimut start <feature>` is typed `$azimut:azimut start <feature>`, and so on. Azimut always gives you the right form.

- **The hook** gives Codex the settings of the project when a session starts. `/hooks` is where you trust it. Until you do, the skills read the settings by themselves. After `codex plugin marketplace upgrade azimut`, which updates Azimut, Codex asks for that trust again.
- **Git** : Codex keeps `.git` read-only, and asks you before each commit.
- **The autopilot needs a rule that you add yourself.** Without it, `$azimut:azimut auto` stops before writing anything and shows you the lines for `~/.codex/rules/azimut.rules`. They let a few git commands, and Claude when it only reads, run outside the sandbox of Codex, with your rights and without a question, **in every folder and every session**, the git hooks of the repository included: one that runs the tests runs the code Codex has just written.
  They stop slips, not a Codex that wants out: a forced push or `--no-verify` can still get through. Protect `main` and `dev` where the repository is hosted, and delete the file to close it all again.
- **With this rule in place, do not open a project that comes from someone else** : a text in its files could have Codex run something outside its sandbox.
- **Claude reviews for security**, since Codex refuses to look for holes. Claude Code has to be installed and signed in. If it does not answer, the feature is built and tested, but not merged, and you are told.
- **Who receives your code** : OpenAI, as in any session of Codex, and Anthropic each time Claude is called: for security, and for what you gave it in `$azimut:azimut choices`. You are told before the first call. Claude works on a copy and runs no command.
- **In autopilot, Claude only reads** : it reviews and judges the sheets. It does not build there, nor take its turn in the relay.

## In Antigravity

The method, the files and the commands are the same as in Claude Code: `/azimut:progress`, `/azimut start <feature>`. A feature begun in another tool goes on at its next step, and a step built here is marked `(antigravity)` in the sheet. Only the command line, `agy`, has been tried, not the app nor the extensions of the editors.

- **Antigravity asks you before each command**, commits included. "Always allow in this conversation" saves you some of the next ones that start the same way, not all: the two medium features it was tried on still asked 44 and 99 times. The answer that is kept in your settings would hold in every project: Azimut never needs it.
- **The autopilot needs a session that you open with rules.** Without them, `/azimut auto` stops before writing anything and shows you the command to type, `agy --settings` with the list of what it lets through: a few git commands, `azimut.py`, the tests of the project, a folder for copies, and Claude when it only reads. **For that session only**, they run without a question, with your rights, and without a sandbox where the machine has none: the tests run the code Antigravity has just written. Check the command of the tests it shows before you type it.
  They stop slips, not an Antigravity that wants out: a forced push or `--no-verify` can still get through. Protect `main` and `dev` where the repository is hosted, and do not open such a session in a project that comes from someone else.
- **In autopilot, what no rule lets through waits** : an installation, the network, a browser. Claude only reads, it does not build nor take its turn in the relay. A new project starts with `/azimut:new`, not `/azimut auto <description>`: the rules need its tests.
- **Outside autopilot, its agents only read and write files** : asked by an agent, the question would end by itself after a minute. The main conversation runs the tests and commits.
- **With its sandbox**, commands run without network and without a question. The machine Azimut was tried on has none, so this has not been tried.
- **An account managed by a company** can refuse commands whatever you answer. Azimut then says so and stops.
- **Claude reviews for security**, as from Codex: Claude Code has to be installed and signed in. If it does not answer, the feature is built and tested, but not merged, and you are told.
- **Who receives your code** : Google, as in any session of Antigravity, and Anthropic or OpenAI each time Claude or Codex is called: for security, and for what you gave them in `/azimut choices`. You are told before the first call. Claude works on a copy and runs no command.

## What you see

**Overview**, the picture at the top: the releases to come if you plan some, each with its goal, its features and how many are delivered, what is in progress, each part of the project, its settings, and what each model brought in the discussions and in the relay: how much of what it proposed was kept, and how often it was left out.

**All projects**, one line each: progress, what is being built, what comes next, what needs you.

![All projects](docs/projects.webp)

**Timeline**: production and integration on top, then each feature growing out of the one it depends on. What is planned and the ideas are on the right.

![Timeline](docs/timeline.webp)

**Versions**: one line per release, opened on demand.

![Versions](docs/versions.webp)

**The sheet of a feature**, one click away from anywhere. You read it, Claude builds from it: the same text serves both.

![Sheet of a feature](docs/sheet.webp)

**In Paseo**, the **Azimut** tab shows the same page, in a tab, in the side panel or on a phone, in Paseo's colors. Pressing a command writes it in the prompt of the agent on screen, without sending it, and the page follows the work without losing
your place. After a `/clear`, *Azimut: next command*, in the search (`Ctrl+K`), writes the one that comes next.

In the sidebar, each workspace shows where its feature stands: `2/5` steps, or a warning when a decision waits for you. **Azimut**, at the top, lists all the projects Paseo knows on the machine; pressing one opens its workspace.

![All projects in Paseo](docs/paseo_projects.webp)

## What is written in your project

These files stay on your disk. Git ignores them, so that a repository, even one made public later, never shows your plans.

```text
roadmap.toml              the parts of the project and its features, in order
roadmap/<id>.md           the sheet of a feature
roadmap/<id>.webp         its picture, if it has one
roadmap/architecture.md   the choices that shape the project, if they were drawn
azimut.toml               how Azimut works on this project, if you chose something
```

```toml
project = "tidebook"
summary = "A logbook for small sailing boats."

[[area]]
id = "log"
title = "Logbook"
summary = "Every trip, written on board."

[[feature]]
id = "photos"               # also the commit scope and the branch name
title = "Photos in an entry"
area = "log"
status = "active"           # idea, planned, active, done, retired
goal = "Attach photos to a trip without filling the phone."
parent = "offline"          # the feature it grows from
release = "0.2"             # the release it is planned for, if you plan them

[[release]]
version = "0.2"             # out once git has the tag v0.2
goal = "A whole trip is kept, with its photos."
```

Dates, versions and what is in production are never written by hand: they are read from git.

**What was searched is kept.** A price, a limit, what a tool can do: the sheet concerned keeps the conclusion, its source and its date, and Claude reads it before searching again. Only a price, a limit or a version found more than a month ago is checked again.

**Their history** is kept by Azimut in `.git/azimut`, a second repository that no push sends. When you come back from an old version that still had these files, they are put back at the next command. All the branches and worktrees share one roadmap. A hook refuses a push that would publish them.

**What you lose with the disk.** Azimut copies them nowhere else: if the disk fails, or the project's folder is deleted, the roadmap, the sheets and their history are gone, unless your own backups hold them. A new clone has the code, not the roadmap.

**A project that already committed its roadmap** is read as before, but `/azimut:convert` comes before anything new is written in it. It asks you first, says what is in the way (a feature in progress, commits not pushed), and leaves the files on your disk as they are. **The past is not rewritten**: the sheets in commits and tags already sent can still be read there, by anyone if the repository is public.
In another clone, the next `git pull` takes the files away; `azimut.py` then gives the command that brings back the last version committed.

## Language

The pages and the messages exist in English and French. They follow your system; `/azimut lang fr` or `/azimut lang en` sets your choice for all your projects, and
the switch at the top right of a page changes it for that visit. What you write in a roadmap stays in the language you wrote it in. Commands are in English.

## Themes

**Graphite**, the one in the pictures above, is a dashboard: separate cards, each tinted by its state, framed tags and thin progress bars. **Neon**, below, is the default. `/azimut theme graphite` sets
Graphite for all your projects; the switch at the top right of a page tries the other one for that visit. The state colors are the same in both.

![The same project in the Neon theme](docs/neon.webp)

## Git

```text
main      ──●─────────────────●──   production only, one tag per version
             \               /
release/0.2   \         ●───●       short-lived, checked in pre-production, fixes only
               \       /
dev       ──────●──●──●──────────   integration
                 \   /
feature/photos    ●─●               one branch per feature, deleted once merged
```

- A commit says which feature it belongs to: `feat(photos): queue that survives a restart`. This is how the page knows when each feature was built.
- One intent per commit, made as soon as it works and its tests pass.
- A hook, installed once per clone with `azimut.py --hook`, refuses a malformed message, work directly on `main` or `dev`, an unknown feature,
  and a new feature on a `release/` branch. Another one refuses a push that would publish the roadmap. They never replace a hook you already have.
- `azimut.py --check` reports the rest: merged branches still there, work started on a feature marked as an idea, commits outside the roadmap.
- Pushing, tagging, deploying and merging into `main` wait for your go. The autopilot pushes `dev`, and only that.

## Agents

The main conversation keeps the decisions, the roadmap and git. Claude calls an agent when it brings a fresh eye, parallel work, or a long read whose conclusion is
all that matters. There are readers for a large codebase, one researcher per outside question still open and a fresh **builder** for each step. An agent's brief is the feature sheet. When the same check fails three times, Claude stops and asks you.

**The order of a delivery** is the same for every medium or large feature. Azimut merges `dev` into the branch, runs the relay if you have one, then runs the whole test suite once. A fresh **tester** tries everything the sheet promises and writes the missing tests. Claude tries only what the tester could not, asking you only for what no tool can reach. Once the problems are fixed, any **reviewers** needed read the diff. Neither tester nor reviewer fixes the code.

**A model for each role.** `/azimut choices` asks which model builds, tests and reviews, and with what effort: the one of the session, another Claude model, or another coding agent such as [Codex](https://github.com/openai/codex), installed and signed in.
Recommended: the other tool reviews, Codex what Claude built and Claude what Codex built, because another model sees other mistakes. It looks for bugs and needless cost. It can change nothing in the project, but **your code is then sent to OpenAI**, or to Anthropic from Codex and Antigravity, and in autopilot that starts before you have answered. If a model for one of these roles does not answer, the session model takes over and you are told why. Security is always read by Claude, even on a small fix. The sheet of a delivered feature says who reviewed it, how many problems were reported and how many were true.

**A relay.** `/azimut choices` also asks which models take each feature further once it is built, one after the other, as many as you list. Each one may change the code, the tests, even the
approach, and fixes what it finds weak instead of reporting it; Claude keeps or undoes each pass, and keeps only what has a reason you would care about. The relay takes the place of the reviewer
for correctness, not of the tester nor of the review for security. Each pass costs time and tokens, and Codex in the relay sends your code to OpenAI, Antigravity (`agy`) to Google. Antigravity
works on a copy and only edits files; Claude runs the tests and brings back what it keeps.

**A model in the discussion.** In `/azimut choices`, choose how hard the first model of the relay should think about each sheet. Autopilot takes the recommended `discuss = "medium"` if unanswered.
With the choice still pending, `discuss = "off"` or an empty relay, the discussion stays between you and Claude.
The critic reads the sheet and code alongside Claude, looking for gaps, simpler designs and the assumption most worth testing. **The model's provider receives your code** (OpenAI for Codex). The critic gets none of your conversation and changes no files.
Claude weighs the suggestions, tags those it uses with their origin, such as `(Codex)`, and says why it set the others aside. The sheet records the count. If the critic fails or takes over ten minutes, the discussion continues. An architectural choice still gets a fresh opinion.

**A critic on request.** `/azimut improve <feature>` has an agent that did not build a delivered feature use it, in a copy of the project, read its code and return four leads at most: what each one changes, the case that shows why, what it costs. At least one removes something, if there is anything to remove.
You can keep any of them or none. Run `/azimut start <feature>` to build the steps you kept. With autopilot on, Claude records its recommendations in `Decided alone` and starts building them without asking.
After delivery, the same `improve` command gives a second round on the result, never a third for the same request. The critic uses the Claude model chosen for tests, or the session's model if another tool runs the tests. The critique sends your code to no other company.

## Under the hood

Everything is in [`skills/azimut`](skills/azimut): `azimut.py` reads the roadmap and git and writes a standalone HTML page in `~/.cache/azimut`. No server, no account,
it sends nothing out of your computer, no dependency beyond the standard library.
The rules Claude follows are beside it: `SKILL.md`, with a map of the phases from the idea to the release, and one file for each part read only when it is needed, such as `build.md` to build and deliver.

```bash
python3 skills/azimut/azimut.py <project>          # the page
python3 skills/azimut/azimut.py <folder> --all     # all projects of a folder
python3 skills/azimut/azimut.py <project> --check  # what disagrees
python3 -B skills/azimut/test_azimut.py            # the tests
python3 -B skills/azimut/test_widths.py            # the page at every width, needs Chrome
npm --prefix paseo install && npm --prefix paseo test  # the Paseo plugin, needs Node 24
```

## Thanks

To [GSD](https://github.com/open-gsd/gsd-core), for the discussion before the code and the decisions written down, and to
[claude-factory](https://github.com/kazax-inc/claude-factory), for testing the risky assumption first, the running skeleton, the reviewer kept apart from the author, and the roadmap beside the chat.

## License

[CC BY-NC 4.0](LICENSE): use it and adapt it with credit, not for commercial purposes.
