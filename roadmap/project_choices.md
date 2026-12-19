## Flow

1. Azimut is updated. I open a project that dates from before.
2. Its page, in the browser and in Paseo, has a box "New in Azimut": one line for each choice to make, and the command that settles them.
3. I press it. Claude asks me each question with its options, the recommended one first, and writes my answers in the settings of this project.
4. The box is gone. My other projects still show theirs: each one is asked on its own.

## Done when

- A new choice shows on the page, in the Azimut tab of Paseo and in `/azimut:progress`, in every project that has not settled it, and nowhere else.
- Until it is settled, the project works exactly as before the update.
- The settings of a project are in one file, which Claude knows from the first message of a session, after a `/clear` and after a compaction too.
- A new or converted project is asked everything at once: it starts with nothing pending.
- Under each choice, two lines: what happens if I do nothing, what changes if I take the recommended option.
- The page always has a small section with the settings of the project, even when nothing is pending.
- A feature of Azimut that affects projects cannot be delivered without saying what it asks of the older ones.

## Decisions

- **One file for the settings, `azimut.toml`**, next to `roadmap.toml` and committed like it: what the project is stays apart from how Azimut works on it. The user asked for it.
- **Read at the start of each session, by the hook that already exists** (`azimut.py --session`), which hands its content to Claude. Tried on 2.1.353 with `agents_md` : what the hook says reaches the model. Reading it again at every prompt was set aside: it stays in the conversation, as `AGENTS.md` does.
- **Agents do not get what the hook says** : their brief carries the settings that concern them.
- **Other harnesses have no such hook** : `AGENTS.md` has one line that points to `azimut.toml`.
- **A missing key is a choice to make** : no version number to compare. Choosing to stay as before is written too, otherwise the question would come back.
- **Azimut keeps the list of its choices in one file**, `skills/azimut/choices.toml` : the question, the options, the recommended one, what happens without an answer.
- **A change without a choice goes through the same box**, with nothing to answer but "seen".
- **Nothing at the start of the session, nor on the page of all projects** : the user chose the page, Paseo and `/azimut:progress`.
- **Each project on its own** : no answer is carried from one to another.
- **The autopilot takes the recommended option** and writes it in `Decided alone`, like any choice it makes. Without the autopilot, nothing changes until the user answers.
- **`/azimut choices`** settles what is pending, and shows or changes what was settled.
- **`autopilot` moves to `azimut.toml`** ; in `roadmap.toml` it is still read, so that no project breaks.
- **Nothing can be put off** : a choice leaves the box when it is settled, "stay as before" included. Setting it aside was proposed, and not kept: it would be forgotten.
- **The setting of the autopilot by machine stays** : the project's own wins over it.
- **A test guards the rule** : every feature of Azimut delivered from this one on is either in `choices.toml` or in its list of those that ask nothing.
- **`autopilot` is in `choices.toml` but never pending** (`optional = true`) : otherwise every project would have a box for a setting most do without, and `model_roles` is the first real choice. Not answering means that the setting of the machine applies, as before.
- **The first option is the recommended one, and says so** (`recommended = true`, checked by the test); "stay as before" is one of the options. With its place alone, Claude twice presented "stay as before" as the advice.
- **An answer may be any value**, a table too, and `open = true` accepts one that is not in the list: `model_roles` needs both. Elsewhere, a value that is not offered is reported by `--check`.
- **What is pending is not a mistake** : `--check` says it without the `!` and without failing, and it is not in `problems`, which the page of all projects counts.
- **`azimut.toml` broken: the autopilot is off**, even on a machine where it is on, and nothing is pending. The file may say `autopilot = false`, and what was settled would be asked again.
- **`azimut.toml` wins over `roadmap.toml`** for `autopilot` ; the old place is not reported, nothing is wrong with it.
- **After a compaction, the settings and nothing else** : the hook runs then with `--session compact`, and does not touch `CLAUDE.md`. A rename in the middle of a conversation would land in work in progress.
- **The file is handed over as it is, last in the message**, after one sentence that says what it is and which file it comes from: nothing written in it can pass for a word of Azimut. Its mistakes are said before it, without a word of the file, not even the name of a key.
- **The user sees nothing of it** : only Claude is told, even when the file is broken; the page and `/azimut:progress` say it to the user. No file, or no setting in it: not a word to Claude either.
- **Only a plain file of 8,000 bytes at most is read** : no link, folder or device. A cloned repository could otherwise fill the memory at the start of a session, or have a private file read. Anything else counts as broken, and so do a number over 64 bits and more than 20 tables one in the other: Python reads them and cannot write them back. Set aside: following a link that stays in the project, for nobody's need.
- **Not handed again when a session is forked** : its conversation already holds it.
- **The line of `AGENTS.md` is written once, in `/azimut`** ; `/azimut:new` and `/azimut:convert` refer to it. An older project gets it when its `azimut.toml` is written, never an `AGENTS.md` made for it: next to a `CLAUDE.md`, it would ask for a merge at each session.
- **The line of the box is the question, the name among the settings is the title**, as on the picture. A change without a choice has its title, then what changed, with neither "if you do nothing" nor "recommended".
- **The box is above the tabs, the settings are at the bottom of the overview** : what is pending is seen from every tab, what is settled only where one looks for it.
- **The settings list what can be set, answered or not**. An unanswered one says "to choose", or what applies meanwhile if it is optional. A change that was only to read is not in it, nor is a key this Azimut does not know: "To put right" already says it.
- **An answer shows the name of its option** ; any other value shows as it is written, a table with one line per key.
- **`autopilot` still in `roadmap.toml` shows as settled**, since it applies. Changed by `/azimut choices`, it leaves `roadmap.toml`: taken out of `azimut.toml` one day, the old answer would come back.
- **The answers are committed on `dev`**, `docs(roadmap): settle <ids>`, then `dev` is merged into the branch one was on: written on that branch only, the other ones would be asked again. With files not committed, or `dev` checked out in another worktree (Paseo), they stay on the branch and reach `dev` with it: nothing in progress is moved. What `dev` or the branch of an active feature has already settled is looked at first, never asked again.
- **Two to four options per choice**, checked by the test: `AskUserQuestion` takes no more.
- **A broken `azimut.toml` is corrected with the user before anything is asked** : what was settled cannot be read.
- **The autopilot writes the choice in the sheet of the feature it is about to build** : a choice of the project belongs to no feature, but this is where the review looks, and `azimut:new` already does so for the name or the base. Set aside: a file or a section of its own, for a few lines that go away.
- **That line does not make the feature ready** : otherwise the autopilot would build it without having discussed it.
- **In the review, such a line adds no step** : kept, it goes, `azimut.toml` says it already; changed, the new answer is written there. What was built meanwhile is not built again.
- **The autopilot never writes "seen"** : only the user can have seen it. A new or converted project has it written without a word: nothing changed for it.
- **`project_choices` asks nothing of older projects** : no answer is needed to go on as before, and `autopilot` is still read in `roadmap.toml`. `asks_nothing`, at the top of `choices.toml`, says so; nothing but the test reads it.
- **What was delivered before the rule is a closed list of ids, in the test** : dates do not tell two features of one day apart, and the tag `v0.5` is missing from a shallow clone. History does not change, so the list does not go stale.
- **Only `done` is held to the rule** : a retired feature has nothing left to ask. It may stay in either place, to say that it is gone. An id that is not in `roadmap.toml`, or that is in both places, is refused.
- **The rule is written at the top of `choices.toml` and in the message of the test** : not in `SKILL.md`, which every project reads and which it does not concern, nor in an `AGENTS.md` made for one rule. *Deliver* runs the tests before the status is `done`, so the test also names the active feature that has not said it yet, without failing.
- **The commands of the page and of both README are compared by a test** : only a comment tied them. `/azimut choices` has a section of its own there, as the other settings are for all projects.

- **Security: `azimut.toml` is written by whoever writes in the repository**, perhaps someone else. Protected: the page, where its content is only ever text; the terminal, where an odd key is quoted; the files outside the project, never read through it; the start of a session, which it cannot break; what Azimut says to Claude, since the file comes last and is named as a file of the project. Not protected: Claude reads it as it reads `AGENTS.md`, and `autopilot = true` in a repository turns it on, as it already did in `roadmap.toml`. The permissions of Claude Code stay the barrier.

## Edge cases

- `azimut.toml` is broken: the page says where, and the project works with the defaults.
- A setting that Azimut no longer knows, or does not know yet (older Azimut on another machine): kept in the file, ignored, reported by `--check`.
- No file at all: every choice is pending, nothing else changes.

## Steps

- [x] `azimut.toml` and `choices.toml` read by `azimut.py`: what is pending, in `--progress`, `--json` and `--check`, with `autopilot` moved
- [x] The content handed over at the start of a session, after a compaction too, and the line in `AGENTS.md`
- [x] The box and the section of the settings on the page, in the browser and in Paseo
- [x] `/azimut choices`, asked at once by `/azimut:new` and `/azimut:convert`, taken alone by the autopilot
- [x] The test that guards the rule, README in both languages

## Out of scope

- The models themselves: `model_roles`, the first real choice to go through this.

## Where in the code

- `skills/azimut/choices.toml` : the choices, with their format at the top
- `skills/azimut/azimut.py` : `read_settings` (what is settled, pending, mistaken), `read_autopilot`, `translate` ; `settings` and `pending` in the data of the page (texts in both languages) and in `--json` (one language)
- `skills/azimut/azimut.py` : `hand_over` (what Claude is told of `azimut.toml`), `start_session` ; `hooks/hooks.json` : when, with a compaction apart
- `skills/azimut/project.html` : `#news` (the box) and `#settings`, as text only, never HTML ; `list_settings` in `azimut.py` gives the settings, in `choices` of the data of the page ; `paseo/client/look.ts` : the title of the box in the Paseo theme
- `skills/azimut/test_widths.py` : `ANSWERS`, what the box and the settings say for each `azimut.toml`, one with HTML in it ; the command pressed in Paseo
- `skills/azimut/SKILL.md` : the line for `AGENTS.md` at the top, the settings in the brief of agents under *Agents* and *Start*
- `skills/azimut/test_azimut.py` : `check_choices`, `check_session` (runs the commands of `hooks.json`), `check_older_projects` (the rule), `check_command_list` (`COMMANDS` of `common.js` against both README)
- `skills/azimut/SKILL.md` : *Choices* (`/azimut choices`), rule 2 of *Autopilot* and its review ; `skills/new/SKILL.md` (step 5, *In autopilot*) and `skills/convert/SKILL.md` (step 6): asked at once
- `skills/progress/SKILL.md` : what is said of them in `/azimut:progress`
