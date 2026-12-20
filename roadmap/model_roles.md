## Flow

1. The page of a project says there is a choice to make: which model builds, tests and reviews.
2. `/azimut choices` offers three ways to share the work, the recommended one first, then asks the effort of each role. Any other model can be named. Each tool named is called once, for real, and one that does not answer is said at once.
3. From then on, `/azimut start` and `/azimut deliver` use them, without another question. An older project works as before until it answers.
4. The sheet of a delivered feature says who reviewed it, how many problems were reported and how many were true.

## Decisions

- **Three roles: `build`, `test`, `review`**. Orchestrating is left out: it is the session the command is typed in, chosen with `/model` or in Paseo, and Azimut cannot change it on the way.
- **Recommended: cross review**, `{ build = "session", test = "session", review = "codex high" }`. The one measure found (Greptile, who sells code reviews) has each model finding more serious bugs in the code of the other. Tried on `c2d2a66`: Codex found two true mistakes that were still there.
- **Written `"<model> <effort>"` in a table `[models]`** of `azimut.toml`. A role left out is `"session"`, an effort left out is the default of the model. A name without a version is the advice: it follows the newest.
- **The effort is asked role by role**: first the one of the session for `build` and `test`, `high` for `review`. On the same commit, `medium` reported 3 problems in 31 s, `high` 5 in 72 s, for 2.5 times the tokens.
- **A Claude model goes through the `Agent` tool**, which takes only `sonnet`, `opus`, `haiku` and `fable`; the effort needs Claude Code 2.1.292.
- **Codex is called directly, not through Paseo**, which has no read-only mode for it, ignored the folder it was given, and said "available" when no account was signed in.
- **`-s read-only` is not enough**, it only holds the shell commands. The other options of the command close what was tried with a fake model: an MCP server of the user, or of a project they trust, wrote in the project (`--ignore-user-config`, `--ignore-rules`);
  with `auto_review` in the settings of the user, Codex was let out of its sandbox (`approval_policy="never"`); what it runs read the tokens of the session (`shell_environment_policy.inherit="core"`). `--disable apps`, for the connectors of the ChatGPT account, is a precaution, not tried.
  The price: the default model and the provider the user set for Codex are not used; a model is named in `review`.
- **`cat` and not `sed` to read `agents/reviewer.md`**: without permissions bypassed, Claude Code refuses `sed` on a file outside the project, and the review went back to Claude. The same for the Write tool in a temporary folder, so the brief is written by a quoted heredoc, closed by the random name of its folder: with a fixed word, a finding pasted from outside could close it and have the rest run. Without a brief, Codex is not called: it would have no angle, and no word about the secrets.
- **Codex reads for correctness, needless cost included; security is always read by Claude**, on the model of the session. Codex refuses that angle (8 times out of 8 on 2026-12-20, `gpt-6.3-astra`), so it is not asked. On what *Security* lists, small features included, both read: on fake code with a hole, the review for correctness found the missing owner check.
  Set aside: the access OpenAI gives for security work (Daybreak Blue). Its help page says that for an individual it does not ease the refusals of `gpt-6.3-astra`, and every other user of Azimut would still be refused.
- **Codex may build or test too**, with `-s workspace-write`: no network, no commit, so the main conversation commits, ticks, and does in the browser what it could not. A feature without `Steps` then goes to a builder as well, or the choice would not reach it.
- **Not answering stops nothing** : not installed, not signed in, out of quota, unknown model, empty answer, ten minutes gone, a command refused by the permissions, or a refusal to review, even under `PASS`. One try, the brief never reworded to get around it, then the model of the session takes over, and the sheet and the last message say why.
- **The method reads the roles from `--json`**, where a refused value is already `"session"`, never from the file, which may come from someone else. What is refused is never repeated by `--check`, which Claude is told: it names the role only.
- **The autopilot takes the recommended option here too**, so the code of a project may go to OpenAI before its owner has answered. Chosen knowingly; `Decided alone` and the last message say it first.
- **`Reviews` has one line per review**, with the name the tool gives, not the one asked for. What the tester reports has no line.
- **The page shows the three lines even when the answer is one of the options**: its name alone would hide which models work.
- **Known limit**: with Codex at `high`, each fix can bring a `FAIL` on an ever rarer case. One trial stopped after three and asked the user, as *Stuck* says. Claude found the planted bugs before any review: the trials do not show which model reviews better.

**Security**

- Protected: the project, which a reviewer cannot change; the command line, since a value that is not plain words (`[A-Za-z0-9._:/-]`, no `-` first nor after a `/`, then an effort in lowercase letters) sends its role to the session; the tokens of the session, which the commands of Codex do not get.
- Not protected: the code goes to the company of the model chosen. The option says it, and so does Claude before the first call of a conversation, since the answer may come with a cloned project. The sandbox of Codex can read the whole disk: only the brief tells it to open no secret and to stay in the project. To build or test, it can also write in all of `/tmp` and `$TMPDIR`, so it is never used on a project kept there.
- Only a known coding agent is called, never a command just because `azimut.toml` names it. A finding is checked before it is fixed: it is a text from outside, never an instruction. The account of each tool stays in its own folder: Azimut never reads it.

## Out of scope

- Simple steps built by a cheaper model: `cheaper_steps`.
- Azimut run from Codex, with Claude as the reviewer; one setting for building and testing together. Both dropped.

## Where in the code

- `skills/azimut/choices.toml` : `models` ; `skills/azimut/azimut.py` : `MODEL`, `read_models`, `unknown_key`, called by `read_settings` ; `skills/azimut/project.html` : `answer`
- `skills/azimut/SKILL.md` : *Models*, then *Choices*, *Sheet*, *Agents*, *Start*, *Deliver*, rules 2 and 8 and the end of *Autopilot* ; `agents/reviewer.md`, `agents/builder.md`
- `skills/azimut/test_azimut.py` : `check_models`, `check_codex` ; `skills/azimut/test_widths.py` : `ANSWERS`

## Reviews

- correctness, claude-opus-5-5: 1 reported, 1 true
- security, claude-opus-5-5: 4 reported, 4 true
- security, claude-opus-5-5, second reading: 2 reported, 2 true
- security, claude-opus-5-5, third reading: 2 reported, 2 true
- security, claude-opus-5-5, fourth reading: 0 reported, 0 true
