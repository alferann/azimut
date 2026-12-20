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

- **One file for the settings, `azimut.toml`**, next to `roadmap.toml` and committed like it: what the project is stays apart from how Azimut works on it. `autopilot` moves there; in `roadmap.toml` it is still read, so that no project breaks, and the setting of the machine comes last.
- **A missing key is a choice to make** : no version number to compare. "Stay as before" is written too, otherwise the question would come back, and nothing can be put off: it would be forgotten.
- **What there is to choose is in `choices.toml`**, with its format at the top: two to four options, which is what `AskUserQuestion` takes, the recommended one first and marked: left to guess it, Claude twice gave "stay as before" as the advice. `open` accepts another value, `optional` is never pending: `autopilot` is, or every project would have a box for a setting most do without.
- **A change without a choice goes through the same box**, with nothing to answer but "seen". The autopilot never writes it: only the user can have seen it.
- **Shown on the page, in Paseo and in `/azimut:progress`**, not at the start of a session nor on the page of all projects. What is pending is not a mistake: `--check` says it without failing.
- **Handed to Claude by the hook that starts a session**, after a compaction too, where it does nothing else. Set aside: reading it at every prompt. Agents do not get it, so their brief carries the settings that concern them; other harnesses find it by a line of `AGENTS.md`.
- **Security: `azimut.toml` is written by whoever writes in the repository**, perhaps someone else.
  Protected: the page, where its content is only ever text; the terminal, where an odd key is quoted; the files outside the project, never read through it; the start of a session, which it cannot break; what Azimut says to Claude, since the file comes last, named as a file of the project, with not a word of it before.
  Not protected: Claude reads it as it reads `AGENTS.md`, and `autopilot = true` in a repository turns it on, as it already did in `roadmap.toml`. The permissions of Claude Code stay the barrier.
- **Only a plain file of 8,000 bytes at most is read** : no link, folder or device, no number over 64 bits, no more than 20 tables one in the other. Anything else counts as broken. Set aside: following a link that stays in the project, for nobody's need.
- **Broken, the project works with the defaults and the autopilot is off**, even on a machine where it is on: the file may say `false`. Nothing is pending then, or what was settled would be asked again.
- **The answers are committed on `dev`**, then `dev` is merged into the branch one was on. With files not committed, or `dev` checked out in another worktree, they stay on the branch. What `dev` or a branch not merged yet has already settled is looked at first, never asked again.
- **The autopilot takes the recommended option** and writes it in `Decided alone` of the feature it is about to build: this is where the review looks. That line does not make the feature ready, or it would be built without having been discussed. In the review, it adds no step.
- **Each feature of Azimut says what it asks of older projects**, in `choices.toml`: a choice, or its id in `asks_nothing`. A test refuses a delivered one that does not, from this one on; those before it are a closed list, as dates do not tell two features of one day apart. `project_choices` itself asks nothing.

## Edge cases

- A setting that Azimut no longer knows, or does not know yet (older Azimut on another machine): kept in the file, ignored, reported by `--check`.
- No file at all: every choice is pending, nothing else changes.
- A whole number over 15 digits, or `1.0`, shows rounded on the page: no setting has such a value.

## Out of scope

- The models themselves: `model_roles`, the first real choice to go through this.

## Where in the code

- `skills/azimut/choices.toml` : the choices, their format, `asks_nothing`
- `skills/azimut/azimut.py` : `read_own` and `check_values` (what is accepted of the file), `read_settings`, `list_settings`, `read_autopilot`, `hand_over` ; `settings` and `pending` in `--json` ; `hooks/hooks.json` : when a session gets them
- `skills/azimut/project.html` : `#news` (the box) and `#settings`, as text only ; `paseo/client/look.ts` : the box in the theme of Paseo
- `skills/azimut/SKILL.md` : *Choices* (`/azimut choices`), rule 2 of *Autopilot* and its review ; `skills/new/SKILL.md`, `skills/convert/SKILL.md` : asked at once ; `skills/progress/SKILL.md`
- `skills/azimut/test_azimut.py` : `check_choices`, `check_session`, `check_hostile_settings`, `check_older_projects`, and their neighbours ; `skills/azimut/test_widths.py` : `ANSWERS`

## Reviews

- correctness, codex/gpt-6.3-astra high, of the fix of the limits: 0 reported, 0 true
- security, claude-opus-5-5, of the fix of the limits: 0 reported, 0 true
