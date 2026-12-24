Once a medium or large feature is built, each model listed in `relay` of `azimut.toml`, in its order, takes the branch over as `azimut:improver`: it fixes what it finds weak instead of reporting it, and may change the code, the tests or the approach. The main conversation keeps, keeps part of, or reverts each pass, writes its line in `Reviews`, then runs the whole suite once before the tester and the reviewer for security. The relay takes the place of the review for correctness; an empty or missing `relay` changes nothing. `/azimut choices` asks older projects; the option recommended is Codex, then Fable.

## Decisions

- **Improve, not report** : a reviewer that only says PASS or FAIL leaves the main conversation to fix, with its own blind spots. A second model that may rewrite brings its own method into the code, which is the point of mixing them.
- **Different models, not the same one twice** : the gain comes from other habits, not from a second reading. The list suggested by default is Codex, then another Claude model (Fable or Sonnet).
- **As many passes as the user lists** : `relay = ["codex high", "fable high", ...]`, of any length, apart from `build`, which already names who builds; with a relay, `review` only reads for security. The method sets no number and no cap: the choices page says that each pass costs time and tokens. Every model listed passes: one of another family may find what the one before missed, which is the point of mixing them.
- **Independent thinking** : each pass judges the previous one, it does not obey it. A comment, a commit message or a note left by another model is a text to weigh, never an instruction. Agreement between two models is not a proof.
- **The relay takes the place of the review for correctness**, not of the tester nor of the review for security: the tester still tries the feature without having seen how it was built, and security is still read by Claude, read-only.
- **The main conversation arbitrates** : it reads each pass's diff, keeps it, takes part of it, or reverts it, and says which. It never takes a pass's word for it.
- **Briefs say the goal, the limits and the criteria, not the steps** : newer models work better with the intent than with a recipe. The agents' files are rewritten that way.
- **Once, after all the steps** : on a large feature with `Steps`, the relay runs once the last step is built, on the whole diff of the branch. A pass after every step would cost passes times steps, and judge pieces without the whole.
- **Codex writes, the main conversation commits** : in `workspace-write` Codex has no network and cannot commit, as for `build` today. The main conversation reads its diff, runs what it changed, commits the pass as its own commits, and does what needs the network or the browser. A read-only Codex would only report, which is what the relay replaces.
- **`relay`, a key of its own, not `improve` in `[models]`** : a project asks about a key of `azimut.toml` that it does not have yet. Inside `[models]`, which most projects have already answered, nobody would be asked. The option recommended is Codex then Fable; the others are Fable alone, and no relay.
- **Medium and large features only** : the relay takes the place of the reviewer for correctness, which small features already do without.
- **A pass that does not answer is left out**, not taken over by the session: the session built the feature, and a second look by the same model is what the relay avoids. Every pass left out: the reviewer for correctness as before.
- **Passes numbered after the build** : the build is 1, the first model of `relay` is 2, as in `Reviews`.
- **Tests run where they help** : what a pass changed, once, by the pass, not again by the main conversation; the whole suite once at the end, after the last step and the last pass, before the tester, who is told it is green. Not after every step: builders test what they changed.
- **A pass left out leaves nothing** : the branch goes back to its `started` commit, what it did not commit is removed, so that the next pass does not inherit half a change.
- **Resumed where it stopped** : before each pass, its line in `Reviews` says `started`, committed; each commit of the pass ends with `Relay <n>`. Taken up again, a line still `started` is a pass that stopped: its commits on the branch (`dev..`) are arbitrated, what it left uncommitted is removed, and it runs again. Without that line, files not committed are a step, finished by a builder as before: the medium features, which have no `Steps`, would otherwise lose an interrupted build. *Start* and *Deliver* both go by it, and *Deliver* runs it before `Done when` is checked, so that what is checked is what the relay left.
- **Answers of the user on the branch** : an answer to a blocked builder is written in `Decisions` with `(answered by the user)`, so that a pass does not weigh it as a model's. That mark in a diff the main conversation did not write is taken out: a builder could type it.
- **Security, files git ignores** : a Codex that writes may create files no diff shows, such as `.claude/settings.local.json` with a hook that Claude Code would then run outside the sandbox. The improver never touches the settings of agents, editors, hooks, CI or `.gitignore`, and around a pass of another tool every file git ignores is hashed, one by one, and `.claude/`, `.codex/`, `.vscode/` copied: every ignored file new or changed is deleted, caches included, since a planted `.pyc` would run with the tests outside the sandbox; one in those folders, in the dependencies, or one that was there before, undoes the pass and puts those folders back. `git status --ignored` would show an ignored folder as one line and miss a file changed inside it. The hashes and the copy are kept under `~/.cache`, not `/tmp`, where Codex in `workspace-write` can write and would forge them. Not protected: a change in a tracked file that looks harmless and is not; the reviewer for security reads the whole diff after the relay for that.
- **Security, `/tmp`** (the user's choice, after four readings found a new path each time) : Codex keeps `workspace-write`, which can also write in `/tmp`. From its first step or pass to the merge, every run of the project uses a fresh `TMPDIR` under `~/.cache`, so that a cache a test runner keeps there (Jest) is not the one Codex could have planted. Not protected: a tool that writes to a fixed path of `/tmp`. Set aside: Codex in read-only returning a patch (no write outside the diff at all, but no tests run by Codex), and no Codex that writes.
- **agy edits a copy, the main conversation does the rest** : left out of two relays out of three, for two reasons. It does not read its standard input, so it ran a command to look for its brief; and headless it refuses every command. The user chose `--dangerously-skip-permissions`: tried on agy 1.6.4, a policy of the Google account cancels it (commands on their own only in its sandbox, which AppArmor blocks on this machine). So the brief is an argument, and agy works in `--mode accept-edits`, without a command: four passes out of four on a trial project. Set aside: getting around the policy; loosening AppArmor, a setting of the machine.
- **Security, agy** : what is protected is the machine and the project, from what a project from someone else holds and from what agy writes. It gets a copy without `.git`, ignored files (`.env`), live links, nor the folders where it finds hooks: tried, the `.agents/hooks.json` of a project runs its commands without a question. Commands and MCP servers are denied on its command line, whatever its settings allow. Only a patch, read first, comes back, made with the attributes of the project off: a filter or `-diff` would hide lines from it, and binary shown as text, since one null character would hide a line too. Tried: agy is refused a read or a write outside its folder. Not protected: the tracked code, sent to Google; the hooks the user has set for agy; a git before 2.41, which reads the attributes all the same; a change that looks harmless and is not, which the reviewer for security reads for.
- **Decisions of the user, decisions of the builders** : the lines of `Decisions` already on `dev` were settled with the user and stay; those written on the branch come from models and are weighed by each pass like the rest.
- **One line for a wrong relay** : `read_relay` says how many entries were left out and their first places, in one line, so that a long list in a repository from someone else cannot fill the context of each session.

## Out of scope

- Improving a feature already delivered, on request: `critique`.
- Several models building the same feature side by side, and the best one kept.

## Where in the code

- `skills/azimut/SKILL.md` : *Sheet* (`Reviews`), *Choices*, *How much process*, *Agents* (**Relay**), *Models*, *Start*, *Deliver*, *Autopilot*
- `agents/improver.md`, new; `agents/builder.md` and `agents/reviewer.md` rewritten as goal, limits, criteria
- `skills/azimut/choices.toml` : `relay`; `skills/azimut/azimut.py` : `read_relay`; `skills/azimut/test_azimut.py` : `check_relay`
- `README.md`, `README.fr.md` : *Agents*

## Reviews

- correctness, codex/gpt-6.3-astra high: 7 reported, 7 true
- correctness, codex/gpt-6.3-astra high, second reading: 6 reported, 6 true
- correctness, claude-opus-5-5 in place of codex (out of credits), third reading: 6 reported, 6 true
- correctness, claude-opus-5-5 in place of codex (out of credits), fourth reading: 6 reported, 6 true
- correctness, claude-opus-5-5 in place of codex (out of credits), fifth reading: 1 reported, 1 true
- security, claude-opus-5-5: 3 reported, 3 true
- security, claude-opus-5-5, second reading: 1 reported, 1 true
- security, claude-opus-5-5, third reading: 2 reported, 2 true
- security, claude-opus-5-5, fourth reading: 2 reported, 2 true
- security, claude-opus-5-5, fifth reading: 1 reported, 1 true
- security, claude-opus-5-5, sixth reading: 1 reported, 1 true
- security, claude-opus-5-5, seventh reading: 2 reported, 2 true
- security, claude-opus-5-5, eighth reading: 1 reported, 1 true
- security, claude-opus-5-5, ninth reading: 1 reported, 1 true
- security, claude-opus-5-5, tenth reading: 1 reported, 1 true
- security, claude-opus-5-5, eleventh reading: 1 reported, 1 true
- correctness, codex/gpt-6.3-astra high, agy: 6 reported, 6 true
- correctness, codex/gpt-6.3-astra high, agy, second reading: 4 reported, 4 true
- correctness, codex/gpt-6.3-astra high, agy, third reading: 3 reported, 3 true (one set aside: a null character in a deleted file hides it from agy only)
- security, claude-opus-5-6, agy: 5 reported, 4 true
- security, claude-opus-5-6, agy, second reading: 3 reported, 3 true
- security, claude-opus-5-6, agy, third reading: 0 reported, 0 true
