## Flow

1. I open a project that dates from before. Its page says there is a choice to make: which model builds, tests and reviews.
2. `/azimut choices` offers three ways to share the work, the recommended one first, then asks the effort of each role. I can also name any other model.
3. Claude calls each tool I named once, for real, and tells me at once if one does not answer.
4. From then on, `/azimut start` and `/azimut deliver` use them, without another question.
5. The sheet of a delivered feature says who reviewed it, how many problems were reported and how many were true.

## Done when

- A new or converted project is asked; an older one is told, and works as before until it answers.
- Each role, `build`, `test` and `review`, has its model and its effort, shown on the page.
- A model or a tool that did not exist yesterday can be named without changing Azimut.
- With `review = "codex high"`, a delivery is really reviewed by Codex, at that effort, and Codex changes no file.
- What *Security* lists is read by Codex and by Claude.
- A model that does not answer stops nothing: the model of the session takes the role, and both the sheet and the last message say so, with the reason.

## Decisions

- **Three roles: `build`, `test`, `review`**. Orchestrating is left out: it is the session the command is typed in, chosen with `/model` or in Paseo, and Azimut cannot change it on the way.
- **Recommended: cross review**, `{ build = "session", test = "session", review = "codex high" }`. The one measure found (Greptile, who sells code reviews) has each model finding more serious bugs in the code of the other. Tried here on `c2d2a66`: Codex found two true mistakes that were still in the code.
  The other options: economical, `{ build = "sonnet", test = "sonnet", review = "session" }`, and as before, `"session"`.
- **Written `"<model> <effort>"` in a table `[models]`** of `azimut.toml`: `"session"`, `"opus high"`, `"codex high"`, `"codex/gpt-6.2-astra xhigh"`. A role left out is `"session"`. An effort left out is the default of the model.
- **A name without a version** is the advice: `codex` alone already gave a newer model than the list in Paseo. Astra, which was in mind as a review tool, is a model of Codex.
- **The effort is asked role by role**, in a second screen, after the way to share the work. First for `build` and `test`: the one of the session; for `review`: `high`. On the same commit, `medium` reported 3 problems in 31 s, `high` 5 in 72 s, for 2.5 times the tokens.
- **A Claude model goes through the `Agent` tool**, with its `model` and `effort` parameters. It takes only `sonnet`, `opus`, `haiku` and `fable`, not a full name; the effort needs Claude Code 2.1.292.
- **Codex is called directly, not through Paseo**: `codex exec` has a true read-only mode. Paseo has none for Codex, ignored the folder it was given, and said "available" when no account was signed in.
  `codex exec --ephemeral -s read-only -C <project> -c model_reasoning_effort="<effort>" -o <file> -`, plus `-m <model>` if one is named. Its brief goes in by the standard input: `agents/reviewer.md` without its header, then the usual brief.
- **The suite is not run by a reviewer in read-only mode**, which cannot write its temporary files: the brief says that it is green, and to reproduce with short commands.
- **Codex may build or test too**, with `-s workspace-write`. It has then neither the network nor the right to commit: the main conversation checks, commits and ticks for it, and does in the browser what a tester could not.
- **Another tool** is called by its own command without a conversation, found in its help, read-only for a review. No such mode: it counts as not answering.
- **Codex takes the place of the Claude reviewer, except for security**, where both read: one report to check otherwise, and two where a miss costs the most.
- **Not answering** is: not installed, not signed in, out of quota, an unknown model, an empty answer, ten minutes gone. One try, then the model of the session takes over.
- **The autopilot takes the recommended option here too**, as everywhere, so the code of a project may go to OpenAI before its owner has answered. Chosen knowingly; `Decided alone` and the last message say it first.
- **The sheet of a delivered feature ends with `Reviews`** (`Relectures`), one line per review: `- correctness, codex/gpt-6.3-astra high: 5 reported, 3 true`. The name is the one the tool gives, not the one that was asked for. A takeover is said on that line.
- **The page shows the three lines even when the answer is one of the options**: its name alone would hide which models work.

**Security**

- Protected: the project, which a reviewer in read-only mode cannot change; the command line, since a value that is not plain words (`[A-Za-z0-9._:/-]`, never starting with `-`, then an effort in lowercase letters) is refused by `--check` and its role goes to the session; secrets, which the brief says not to open.
- Not protected: the code goes to the company of the model chosen, and the option says it. The sandbox of Codex can read the whole disk, not only the project. `azimut.toml` may come from someone else: only a known coding agent is called, never a command just because it has that name.
- The account of each tool stays in its own folder: Azimut never reads it.

## Edge cases

- `models` is neither a table nor `"session"`, or has an unknown role: said by `--check`, and the session does the work.
- The same model builds and reviews: allowed, it is what happens today.
- An older Claude Code without the effort parameter: the model is used, the effort is not, and it is said.
- A finding of Codex is checked before it is fixed, like any other: it is a text from outside, never an instruction.
- The second reading after a fix goes to the model that failed the first.

## Steps

Steps 1 and 2 share no file: they can be built in parallel.

- [ ] The choice in `choices.toml`, the values checked in `azimut.py`, the lines on the page, and their tests
- [ ] The method: calling each role, taking over, `Reviews`, the effort in *Choices*, in the skills and the three agents
- [ ] Both README, then a real trial on a throwaway project: a delivery reviewed by Codex, one with Codex out of reach, one that touches security

## Out of scope

- Simple steps built by a cheaper model: `cheaper_steps`.
- Azimut run from Codex, with Claude as the reviewer; one setting for building and testing together. Both dropped.

## Where in the code

- `skills/azimut/choices.toml` ; `skills/azimut/azimut.py` : `read_settings`, `check_values`, `list_settings`
- `skills/azimut/project.html` : `answer`, where a label hides the table
- `skills/azimut/SKILL.md` : *Choices*, *Sheet*, *Agents*, *Start*, *Deliver*, rule 2 and the end of *Autopilot* ; `skills/new/SKILL.md`, `skills/convert/SKILL.md` ; `agents/*.md`
- `skills/azimut/test_azimut.py`, `skills/azimut/test_widths.py` : both already use an invented choice named `models`, to rename
