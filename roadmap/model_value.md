At the bottom of the overview, under the settings, a panel says what each model brought to this project: one row per model, what was kept of its points in the discussions and of its changes in the relay, on how many features, and how often it was left out. It helps decide who stays in `relay` and whether `discuss` is worth it.

## Flow

1. The project page, *Overview*: under the settings, "What each model brought". `gpt-6.3-astra`: in discussion "5 kept of 5, 1 feature", in the relay "12 kept of 12, 2 features".
2. A click on a model unfolds its passes: the feature, its count, the effort. A click on a pass opens the sheet of its feature.

## Done when

- On this project, the panel gives for the relay `gpt-6.3-astra` 12 of 12 on two features and `gemini-4-neon` nothing proposed on one feature, 1 left out; for the discussion, the line of this sheet (counted by hand on 2026-12-23, before this feature's own relay).
- A pass without any change, a pass left out and a pass still running read differently.
- French and English lines count the same, `second reading` before or after the model.
- A line of discussion or relay that cannot be counted is shown as such, with its feature, never dropped in silence.
- No panel when no sheet has such a line.
- It holds at every width, in both themes and both languages, with the keyboard.

## Decisions

- **Discussion and relay only** (the user's choice, Codex) : the two places where the user chooses to add a model, so where a number helps to decide. Set aside: `critique`, sorted by the user on a delivered feature; correctness and security, true 95 to 100% of the time for every model on five projects, which does not tell them apart.
- **One row per exact model** (the user's choice, Codex) : `gpt-6.3-astra`, without its tool (`codex/`) nor its effort, which shows in the detail. Two versions are two models; a new one starts from nothing. Set aside: one row per tool, longer but mixing versions.
- **A table that unfolds** (the user's choice, Codex) : a number can be checked where it comes from. Set aside: totals alone; numbers beside `relay` in the settings, where a model taken out of the relay would vanish.
- **Discussion and relay apart, no overall score** (Codex) : the first model of the relay is alone in the discussions, and each later one gets a feature already improved. Under the title: "points kept, read from the reviews of the sheets".
- **Counts, no percentage** : 14 of 16 relay changes were kept over all the projects of this machine. A rate says almost nothing; how much a model brings and how often it does not answer say more.
- **Every line counts** (Codex) : second readings, relays of a later delivery, retired features too. A feature counts once per model and per column, however many passes.
- **Read from the sheets each time** (Codex) : `read_sheet` returns the passes, the page adds them up. No total stored, nothing in `summarize` (so nothing new for Paseo or the page of all projects), nothing read from `azimut.toml`: changing `relay` leaves history as it is.
- **How a line is read** : in `Reviews` or `Relectures`, a line starting with `relay <n>`, `relais <n>` or `discussion`; any other is not looked at. Between commas, a piece ending in `reading` or `lecture` is skipped, the next one is the model and its effort. Then `left out` (`laissé de côté`), `started`, or the first two numbers after the colon, whatever the words around them ("points, kept", "proposés, gardés"), a space before the colon allowed. A single `0` is 0 of 0. More kept than proposed: cannot be counted.
  Tried on 2026-12-23 with a throwaway script on the 81 review lines of the projects of this machine: 71 read; of the six relay lines, the four with a count were read, the two others are the `left out`. No discussion line existed yet, so its French forms need a test of their own.
- **A model left out keeps its full name** : the lines of *Sheet* in `SKILL.md` show `codex left out`, which would make a row of its own; they become `codex/gpt-6.3-astra medium left out (...)`, the value asked for. The one old line of this project, `agy left out` in `discuss_models.md`, is completed the same way (`agy/gemini-4-neon high`, its `relay` that day). A value without a version (`fable`) stays a row under that name.
- **Order** : the most kept first, then the name.
- **What cannot be counted** is listed at the bottom of the panel, always unfolded: the feature, which opens its sheet, and the line as it is written. In the row of its model, it would only be seen once unfolded.
- **Read a little wider than the lines asked for** : `commencé` and `démarré` for `started`, `left out` after the colon too. `left out` in the comment after a count ("4 changes, 3 kept, 1 left out") does not make the pass left out. The tool is everything up to the last `/`.
- **One review per bullet, or per start of a pass** : a bullet indented, of another kind or missing starts a review too; otherwise the pass vanished, or lent its numbers to the model above. A line that only goes on with the one above stays with it, as in any Markdown; so does a pass both without a bullet and written otherwise than `relay 3,` (`**relay 3**, ...`): two mistakes at once, a limit accepted.
- **Two limits against a sheet from someone else** : a number of more than six digits, or a model and its effort of more than 100 characters, cannot be counted. Paseo refuses an unfolded row whose name is over 200, and would lose the whole place of the reader.
- **A feature counts when the model answered** : a pass left out or running is said beside it ("1 feature, 1 left out"). Several passes left out and nothing else: "left out", "2 times". Unfolded, the discussions come first, then the relay, in the order of the roadmap.
- **In columns above 900 px, stacked under it**, where the rest of the page changes too.

## Edge cases

- Only passes left out: the model has its row, "left out", without a count. Only `started`: "running".
- A pass with nothing proposed: "nothing proposed", not "0 of 0".
- A sheet from someone else: names and numbers are shown as text, never as HTML; a model called `__proto__` or a number of a hundred digits does not break the page.
- On a phone: the name, then "Discussion:" and "Relay:" under it, as in the picture.
- In Paseo, an unfolded row stays unfolded when the page reloads (an `id` on each `details`, as the versions have).

## Out of scope

- How long each pass took, a word when a model brings nothing any more, the sum over all projects, a check when the line is written: ideas `model_time`, `model_drop`, `model_value_all`, `reviews_check`.
- Which model is right more often in the reviews for correctness and security.

## Where in the code

- `skills/azimut/azimut.py` : `read_passes`, `read_pass`, called by `read_sheet` (`passes`)
- `skills/azimut/project.html` : `#models`, after `#settings`; `STAGES`, `broughtBy`, `passLine`
- `skills/azimut/SKILL.md` : *Sheet* (`Reviews`), the examples of `left out`
- `skills/azimut/choices.toml` : `asks_nothing`
- `skills/azimut/test_azimut.py` : `check_model_value`; `skills/azimut/test_widths.py` : `REVIEWS`, `BROUGHT`; `README.md`, `README.fr.md` : *What you see*

## Reviews

- discussion, codex/gpt-6.3-astra medium: 5 points, 5 kept
- relay 2, codex/gpt-6.3-astra high: 2 changes, 1 kept (reading line by line undone: a review that wraps could no longer be counted)
- relay 3, agy/gemini-4-neon high left out (a command refused in headless mode, empty answer)
