When a sheet is discussed with `/azimut:discuss` and `discuss` names an effort, the first model of `relay` judges it as `azimut:critic`, read-only, at that effort, in the background while Claude reads, with the goal, the sheet's path and the paths worth reading, never the conversation. Claude says first that the code is sent to its company. Its points (missing, breaks, simpler, idea) and its `Risk` are weighed before the questions: those kept come up tagged `(Codex)`, those set aside on one line with why, and the sheet gets `- discussion, <model> <effort>: <n> points, <k> kept`. One that does not answer within ten minutes is left out, not replaced. `discuss` missing, `"off"`, wrong, or no `relay`: the discussion is as before. `/azimut choices` asks older projects; the option recommended is `medium`.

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
- **Resolved for the session, the answer on the page** : `resolve_settings` resolves `settings.discuss` where `--json` gives it, not in `read_settings`: the page shows `medium` and its option, and a null there would not say whether it is off or the relay empty.
- **The critic of Claude has `Read`, `Grep`, `Glob`, no `Bash`** : read-only by construction, which a sheet before it is built needs; `critique` adds what a delivered feature needs (running it).
- **In autopilot, in the foreground** : rule 7 of *Autopilot* (nothing running after a turn), in the same message as the first readers, which still run alongside it.
- **An effort a Claude agent does not take becomes `low`** (found by the tester) : `none` and `minimal` serve Codex and agy, the `Agent` tool refuses them; the session says so rather than leave the critic out.
- **No `git status` check in the method** : the read-only mode of each tool keeps it, and the session may write meanwhile (a new idea in `roadmap.toml`). Checked once for real: Codex, `critic.md`, on the sheet of `critique`, answered in 32 seconds, 5 points and a `Risk`, `git status --ignored` the same before and after.

## Out of scope

- The other models of `relay` in the discussion: set aside by the user, for the cost.
- A critique of a delivered feature: `critique`.
- What each model brought over time, on the project page: `model_value`.
- Keeping the critic of another company away from the user's files beyond the rule of `critic.md`: its read-only mode still reads all the user can, as the review and the relay already do.
- Asking before the first call in a project whose `azimut.toml` came from someone else: the user is told, not asked, as for the review and the relay.

## Where in the code

- `agents/critic.md`, new
- `skills/discuss/SKILL.md` : steps 1, 3, 4, 5, 7
- `skills/azimut/SKILL.md` : *Agents* (table, **Critic**), *Models* (`discuss`), *Sheet* (`Reviews`), *Autopilot*
- `skills/azimut/choices.toml` : `discuss`; `skills/azimut/azimut.py` : `EFFORT`, `read_settings` (refuses), `resolve_settings` (resolves, in `--json`); `skills/azimut/test_azimut.py` : `check_discuss`, `check_discuss_odd_relay`, the critic in `check_codex`, and `discuss = "off"` where other checks need nothing pending
- `README.md`, `README.fr.md` : *Agents*

## Reviews

- relay 2, codex/gpt-6.3-astra high: 9 changes, 9 kept
- relay 3, agy/gemini-4-neon high left out (its first command refused in headless mode, empty answer)
- security, claude-opus-5-5: 2 reported, 2 true
