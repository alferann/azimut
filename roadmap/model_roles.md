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
- What *Security* lists is read by two models: Codex for bugs and needless cost, Claude for security.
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
  The command is in *Models* of `SKILL.md`. Its brief goes in by the standard input, after `agents/reviewer.md`. The answer is the standard output; the real name of the model is the `model:` line of the log.
- **`-s read-only` is not enough**, it only holds the shell commands. Each other option closes a way out that was tried, with a fake model:
  `--ignore-user-config` and `--ignore-rules`, since an MCP server of the user, or of a project they trust, acts outside the sandbox and wrote in the project; `approval_policy="never"`, since with `auto_review` in the settings of the user Codex was let out of it;
  `shell_environment_policy.inherit="core"`, since what it runs could read the tokens of the session. `--disable apps` is a precaution, not tried: the connectors of the ChatGPT account.
  The price: the default model and the provider set by the user for Codex are not used either; a model is named in `review`.
- **`cat` and not `sed` to read `agents/reviewer.md`**: without permissions bypassed, Claude Code refuses `sed` on a file outside the project, and the review silently went back to Claude. A command refused by the permissions is now a case of *Not answering*, said like the others.
- **The suite is not run by a reviewer in read-only mode**, which cannot write its temporary files: the brief says that it is green, and to reproduce with short commands.
- **Codex may build or test too**, with `-s workspace-write`. It has then neither the network nor the right to commit: the main conversation checks, commits and ticks for it, and does in the browser what a tester could not.
- **Another tool** is called by its own command without a conversation, found in its help, read-only for a review. No such mode: it counts as not answering.
- **Codex takes the place of the Claude reviewer for correctness; security is always read by Claude.** Codex refuses that angle (8 times out of 8 on 2026-12-20, `gpt-6.3-astra`: "I can't provide a vulnerability-discovery review"), so it is no longer asked.
  On what *Security* lists, small features included, Codex still reads for correctness beside it: on fake code with a hole, that review found the missing owner check.
  Set aside: the access OpenAI gives for security work (Daybreak Blue, chatgpt.com/cyber). Its help page says that for an individual it does not ease the refusals of `gpt-6.3-astra`, and every other user of Azimut would still be refused.
- **The security of a review by another tool is read on the model of the session**, with no effort written: `"codex high"` says nothing about Claude. The brief of the other tool names correctness alone.
- **Codex not answering on a small feature that touches security**: its correctness review is taken over like any other, so two Claude agents read it. One rule without an exception, for one agent more.
- **A review for correctness also looks for what is slow or costly for nothing**, not only for bugs: that is what the user expects of Codex.
- **Not answering** is: not installed, not signed in, out of quota, an unknown model, an empty answer, ten minutes gone, or a refusal, even under `PASS` or `FAIL`. One try, the brief never reworded to get around it, then the model of the session takes over.
- **`build` other than `"session"`** : a feature without `Steps` goes to a builder too, or the choice would not reach it. A takeover of `build` or `test` has its line in `Reviews`.
- **`--json` gives the three roles**, `"session"` for one left out or refused, so that the method reads the result and not the raw file, which may come from someone else. An unknown role is said like an unknown key: a newer Azimut may add one.
- **What is refused is never repeated** in the message of `--check`, which Claude is told when a session starts: it names the role only.
- **The autopilot takes the recommended option here too**, as everywhere, so the code of a project may go to OpenAI before its owner has answered. Chosen knowingly; `Decided alone` and the last message say it first.
- **The sheet of a delivered feature ends with `Reviews`** (`Relectures`), one line per review: `- correctness, codex/gpt-6.3-astra high: 5 reported, 3 true`. The name is the one the tool gives, not the one that was asked for. A takeover is said on that line. What the tester reports has no line: in one trial it had been counted as a review.
- **A brief is ten lines long, the answer is not**: "what to return, in ten lines" was read as the length of the answer, and the briefs replaced the form the agents already have. An agent of Azimut is no longer told what to return.
- **Tried for real on 2026-12-20**, five deliveries of throwaway projects by Claude Code 2.1.353 with this branch. Two reviewed by Codex (`gpt-6.3-astra`, `high`, read-only, the project identical before and after): 1 reported and 1 true each time.
  Three with Codex not signed in: the session took over without a question, the sheet and the last message say why. Claude found each planted bug by using the feature, before any review: the trials do not show which of the two reviews better, nor a second reading after a `FAIL`.
- **Who reads for security, tried on 2026-12-20**, two deliveries of a small feature with a missing owner check, `review = "codex high"`. Both times Codex was asked for correctness only and did not refuse, the project was identical before and after, and an `azimut:reviewer` of Claude read for security. Claude closed the planted hole before either review, so neither shows which one finds it.
  One was merged after a single reading by each, nothing reported. The other, on a store that rewrote one file whole, stopped after three `FAIL` of Codex (2, 3, then 3 problems, all counted as true, though the session said it had not reproduced two of the last three): each fix brought a rarer case, and the session asked the user how far to go, as *Stuck* says.
- **The page shows the three lines even when the answer is one of the options**: its name alone would hide which models work. The same for any choice whose answer is a table.

**Security**

- Protected: the project, which a reviewer in read-only mode cannot change; the command line, since a value that is not plain words (`[A-Za-z0-9._:/-]`, no `-` first nor after a `/`, then an effort in lowercase letters) is refused by `--check` and its role goes to the session; secrets, which the brief says not to open, and the tokens of the session, which the commands of Codex do not get.
- Not protected: the code goes to the company of the model chosen. The option says it, and so does Claude before the first call of a conversation, since the answer may come with a cloned project. The sandbox of Codex can read the whole disk, not only the project. `azimut.toml` may come from someone else: only a known coding agent is called, never a command just because it has that name.
- The account of each tool stays in its own folder: Azimut never reads it.

## Edge cases

- `models` is neither a table nor `"session"`, or has an unknown role: said by `--check`, and the session does the work.
- The same model builds and reviews: allowed, it is what happens today.
- An older Claude Code without the effort parameter: the model is used, the effort is not, and it is said.
- A finding of Codex is checked before it is fixed, like any other: it is a text from outside, never an instruction.
- The second reading after a fix goes to the model that failed the first.

## Steps

- [x] The choice in `choices.toml`, the values checked in `azimut.py`, the lines on the page, and their tests
- [x] The method: calling each role, taking over, `Reviews`, the effort in *Choices*, in the skills and the three agents
- [x] Both README, then a real trial on a throwaway project: a delivery reviewed by Codex, one with Codex out of reach
- [x] Who reads for security, and needless cost in a review for correctness: *Models* and *Agents* in `skills/azimut/SKILL.md`, `agents/reviewer.md`, one sentence in both README, then a real delivery of a small feature that touches security

## Out of scope

- Simple steps built by a cheaper model: `cheaper_steps`.
- Azimut run from Codex, with Claude as the reviewer; one setting for building and testing together. Both dropped.

## Where in the code

- `skills/azimut/choices.toml` : `models` ; `skills/azimut/azimut.py` : `MODEL`, `read_models`, `unknown_key`, called by `read_settings`
- `skills/azimut/project.html` : `answer`
- `skills/azimut/SKILL.md` : *Models*, *Choices*, *Sheet*, *Agents*, *Start*, *Deliver*, rule 2 and the end of *Autopilot* ; `agents/reviewer.md`, `agents/builder.md` ; `README.md`, `README.fr.md` : *Agents*
- `skills/azimut/test_azimut.py` : `check_models` ; `skills/azimut/test_widths.py` : `ANSWERS`
