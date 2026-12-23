## Flow

1. I type `/azimut:discuss <feature>`. Claude says "The code is sent to OpenAI, for the discussion" and launches, in the background, the first model of `relay` as `azimut:critic`, at the effort of `discuss` (`medium`), with the goal of the feature, its sheet if there is one and the roadmap. Not a word of the conversation.
2. Claude reads as usual meanwhile. The critic answers in a minute or two: what the sheet misses, what would break, a simpler design, ideas, and the one assumption that could sink the design.
3. Its risk goes into the throwaway test of step 3 when it is the one that matters. Its points that Claude keeps come up in the questions and the ideas, tagged `(Codex)`; those set aside, on one line with why.
4. The sheet gets `- discussion, codex/gpt-6.3-astra medium: 6 points, 2 kept` in `Reviews`.

## Done when

- With `discuss = "medium"` and a `relay`, `/azimut:discuss` launches the first model of `relay`, and it alone, with `agents/critic.md`, read-only, at that effort, in the background, before Claude has finished reading. Its brief holds the goal, the sheet, the paths to read, and nothing of the conversation.
- The questions of step 4 wait for its answer, ten minutes at most; the reading does not.
- Each point kept shows its origin, `(Codex)`; the points set aside take one line, with the reason.
- `Reviews` gets one line, with the name the tool gives and the count, or `left out (<reason>)`.
- A critic that does not answer is said in one line and the discussion goes on, without it; the session does not take its place, nor does the next model of `relay`.
- Nothing in the project changes because of it: `git status` is the same before and after its call.
- `discuss` missing or `"off"`, or `relay` empty: the discussion is exactly as before.
- In autopilot it is called too; its points kept go into `Decided alone`, with their origin.
- `azimut.py --check` refuses any other value than an effort or `"off"`; `/azimut choices` asks older projects; `test_azimut.py` passes.

## Decisions

- **At the start, in parallel** (the user's choice) : launched as soon as the feature is found, with what Claude has read and not what it thinks, so its look is not anchored on Claude's, and nothing waits on it but the questions. Set aside: a reading of the written sheet before the go, which judges real decisions but already knows Claude's, adds minutes and reopens what the user just settled.
- **The first model of `relay` only** (the user's choice) : one call per sheet, half the cost, fewer repeats to sort. The others still pass once it is built.
- **One key, an effort** (the user's choice) : `discuss = "medium"`, applied to the first model of `relay`, which it follows when `relay` changes; `"off"` for none. `azimut.py` gives it resolved in `settings.discuss` (`"codex/gpt-6.3-astra medium"`, or null), so the session never builds it from the file.
- **Merged, with its origin** (the user's choice) : its points are weighed like any text from another model, never obeyed; those kept become questions, ideas or decisions, tagged with the model's name, so the user can judge over time what it is worth.
- **In autopilot too** (the user's choice) : nobody else questions the sheet there.
- **Its risk feeds step 3** (the user's choice) : the critic names on a line of its own the assumption that could sink the design and how to test it in a minute; Claude tests it if it is the one that matters, or says why not.
- **One `agents/critic.md`, shared with `critique`** (the user's choice) : a model who did not build it judges a feature and proposes, touching nothing. Written here for a sheet before it is built; `critique` adds the case of a feature delivered. One brief to keep, not two.
- **Read-only, for every tool** : Codex `-s read-only`, the command of the review with `critic.md`; Claude the `Agent` tool, `azimut:critic` with `model` and `effort`; agy `--mode plan`, headless, without `--disable-slash-commands`, which turns the plan mode off (tried on agy 1.6.3, with `gemini-4-neon medium`: it reads the project, a write and a command are denied, it answers in 6 to 11 seconds).
- **Nothing of the conversation in the brief** : what the user said stays here, and an unanchored look is the point. The sheet holds no personal data already (*Sheet*).
- **Left out, not replaced** : one try, as every other tool (*Models*). The session is already discussing; another model in its place would cost what the user chose to save.
- **Every discussion, once** : a sheet discussed again calls the critic again, with the sheet as it is; its line in `Reviews` says `second reading`.
- **An effort from a closed list** (relay 2, Codex) : `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`, or `"off"`, the efforts of the tools the method knows. This key alone turns on a call that sends the code to another company: an open rule let `"codex"`, `"medum"` or `"false"` launch a critic. A wrong value counts as `"off"`. Set aside: lowercase letters as for the effort of a model, which a new effort name would not need to wait for.
- **Three options, the others written by hand** : `medium`, `high`, `"off"`; AskUserQuestion takes four at most, so the choice is open and `low`, `xhigh` or `max` are accepted as answers out of the list.
- **Resolved for the session, the answer on the page** : `read_discuss` resolves `settings.discuss` where `--json` gives it, not in `read_settings`: the page shows `medium` and its option, and a null there would not say whether it is off or the relay empty.
- **The critic of Claude has `Read`, `Grep`, `Glob`, no `Bash`** : read-only by construction, which a sheet before it is built needs; `critique` adds what a delivered feature needs (running it).
- **In autopilot, in the foreground** : rule 7 of *Autopilot* (nothing running after a turn), in the same message as the first readers, which still run alongside it.
- **No `git status` check in the method** : the read-only mode of each tool keeps it, and the session may write meanwhile (a new idea in `roadmap.toml`). Checked once for real: Codex, `critic.md`, on the sheet of `critique`, answered in 32 seconds, 5 points and a `Risk`, `git status --ignored` the same before and after.

## Edge cases

- A new idea, not in `roadmap.toml` yet: its goal is given in the brief.
- The first entry of `relay` refused by `--check`: `read_relay` has already left it out, the first valid one is the critic.
- A sheet from someone else: the critic weighs it as any text, and the brief says so.

## Out of scope

- The other models of `relay` in the discussion: set aside by the user, for the cost.
- A critique of a delivered feature: `critique`.
- What each model brought over time, on the project page: `model_value`.

## Where in the code

- `agents/critic.md`, new
- `skills/discuss/SKILL.md` : steps 1, 3, 4, 5, 7
- `skills/azimut/SKILL.md` : *Agents* (table, **Critic**), *Models* (`discuss`), *Sheet* (`Reviews`), *Autopilot*
- `skills/azimut/choices.toml` : `discuss`; `skills/azimut/azimut.py` : `EFFORT`, `read_settings` (refuses), `read_discuss` (resolves, in `--json`); `skills/azimut/test_azimut.py` : `check_discuss`, and `discuss = "off"` where other checks need nothing pending
- `README.md`, `README.fr.md` : *Agents*

## Reviews

- relay 2, codex/gpt-6.3-astra high: 9 changes, 9 kept
- relay 3, agy left out (its first command refused in headless mode, empty answer)
