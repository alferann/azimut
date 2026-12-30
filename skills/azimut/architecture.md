# Architecture

Part of the Azimut method. `SKILL.md`, beside this file, is read first: the sections named here (*Like this*) are there, or in the file it gives for them.

`roadmap/architecture.md` holds the choices that shape a project, so that the user sees each of them with its alternatives, its cost and its reasons before any code. It stays on this disk, like the sheets. What whoever codes must know (the stack, the commands, the limits) is in `AGENTS.md`.

## Where it stands

`architecture`, at the top of `roadmap.toml`, above the first `[[area]]`:

- `"draft"` : nothing is built. The hook refuses every `feat` and `fix`, `--next` stops there and `--progress` says what is left to settle.
- `"approved"` : the user has read the whole and said yes. **Only that yes writes it, never you by yourself**, in autopilot neither: a yes to one choice, or to go on, is not one.
- `"observed"` : drawn from the code of a project already there (*From the code*). It refuses nothing.

Without this key, the project is as before, but for *A big change*. With it, no feature can have `architecture` as its id.

## The file

In the project's language, short enough to be read in one go. Every section other than `Drawing`, `Small choices` and `Reviews` is a choice that shapes the project, its title being what is chosen. Five to eight, two or three for a tiny project: language and framework, storage, hosting, login and access, services outside, what is sensitive.

```markdown
# Architecture

## Drawing

Browser (phone, computer) -> Server (Python, FastAPI) -> SQLite (one file) + Folder of photos (on the disk)

## Storage

| | SQLite | Postgres | Hosted service |
| --- | --- | --- | --- |
| For | one file, nothing to run | many users at once | login and files ready |
| Against | one machine | a server to keep up | your photos at someone else's |
| Cost a month | 0 € | 5 € | unknown: price not found |
| Depends on | nothing | a server | one company |
| To leave it | easy | easy | hard |

- Source (Postgres): https://example.com/pricing, 2026-12-28
- Recommended: SQLite
- Why here: one family, one machine.
- Would change it: a second machine that writes.
- Objection (codex/gpt-6.3-astra): two phones that write at once will wait for each other.
- Answer: a few writes a day, each takes a millisecond.
- Chosen: SQLite, 2026-12-28

## Small choices

- Tests with pytest
- Dates in UTC
- Settled: 2026-12-28

## Reviews

- discussion, codex/gpt-6.3-astra medium: 5 points, 1 kept
```

- **Drawing** : one path per line, each box with its detail in parentheses, `->` for what calls what, `+` for what stands beside. An objection to the whole goes here too, with its answer.
- **Table** : at least two options, or a line `- Only one: <why there is no other>`. All five rows filled for each option, a few words per cell. An option the user brings gets its column like the others. Prices, limits and what a tool can do come from **Research** in `subagents.md`.
- **Cost a month** : a number, or `unknown` when it was not found, never a guess. Any price or limit has its line `Source`, with the address and the date it was read, one line per option. `0` alone is for what runs at home; a free plan is written with its limit, `0 € up to 500 MB`, and so has a source. No price of a private contract, and no secret, as in a sheet.
- **Recommended**, **Chosen** : the name of an option, as in the table. `Chosen` is written when the user has settled that choice, with the date. Without it, the choice is still open. `Settled` does the same for all the small ones.
- **Objection** : the model that made it, by the name its tool gives (*Models*), then its `Answer` on the next line.
- **Before** : settled again, a choice keeps the older one, `- Before: Postgres, 2026-11-02: the second machine never came`, with the date it had been chosen and why it changed.
- **Observed** : the table can have a single option, what the code uses, named by `Chosen`; the date, `Recommended`, `Why here`, `Would change it` and `Settled` are not required.

In French: `Schéma`, `Petits choix`, `Relectures` ; `Pour`, `Contre`, `Coût par mois` (`inconnu`), `Dépend de`, `Pour en sortir` ; `Source`, `Recommandé`, `Pourquoi ici`, `Changerait la réponse`, `Une seule option`, `Objection`, `Réponse`, `Choisi`, `Avant`, `Réglés`.

`azimut.py --check` says what is missing, and any line it does not read: the page would not show it. A draft with choices still open is not a mistake. `azimut.py --json` gives all of it, already read, in `architecture`, with the choices left to settle in `open`.

## From the draft to the yes

Stopped halfway, it goes on at the first thing missing: what is `Chosen` stays. `azimut.py --save "architecture"` after each point, and each answer of 3.

1. **Write** the file, nothing `Chosen` yet. Compare the options for this project: its releases, who uses it, what it holds. Fewest pieces first.
   Login, exposure and sensitive data are choices of their own, or together in a tiny project, never small ones, even when the answer is "none".
2. **The opponent**, before the user sees anything (*Agents*, **Critic** in `subagents.md`). A serious point goes under its choice, as `Objection` and `Answer`; one that convinces you changes the table or the recommendation too, and the answer says so. The others take one line in the chat, with why. Then `--check`.
3. **One by one** : open the page, then with AskUserQuestion one choice at a time, the hardest to undo first: the recommended option first, each with what it changes and costs, and the objection if there is one. An option the user brings is searched and gets its column. Then the small ones, in one list and one question. That tool missing or in error: the same in the chat, ending your turn at each choice.
4. **The whole** : show the drawing, what was chosen for each, what it costs a month in all, what depends on whom, and what is still `unknown`. Ask for the yes, alone in its question. A no: the choices they name lose their `Chosen` and are settled again, the others stay, then the whole again.
   Yes: `architecture = "approved"`, the roadmap put right if a choice changed it, `--save`, `--check`. For a new project, the skeleton comes next (step 6 of `azimut:new`).

## A big change

What counts as one is in *How much process*. Only that choice comes back: the others stay settled, `architecture` in `roadmap.toml` does not move, and only the feature that brings it waits, with the question as one point of its `To decide`. In autopilot, stop at that point, with the option you recommend: the feature is parked.

1. **Write it** in the existing table of that choice in `roadmap/architecture.md`. Add a column for each new option. For the present one, `To leave it` says what moves (code, data). Update `Recommended`, `Why here` and `Would change it`. `Chosen` stays until the user answers.
   No `roadmap/architecture.md`, or no `architecture` key in `roadmap.toml` (the file can be a feature's sheet) means the table and its lines go in `Decisions` of the feature concerned. Create no architecture file for that.
   A new choice in an approved or observed project also starts in the sheet. The first option is to do without. This keeps the project settled without inventing a past decision. Save the table and the question with `--save` before asking.
   In a draft, it is one more choice of the file, settled with the others. A feature whose discussion is not finished is `idea` meanwhile: its sheet now has `Decisions`, and would pass for ready.
2. **The opponent**, on this choice alone, as in 2 of *From the draft to the yes*, even if a critic has read the sheet. If it already judged this table (*Agents*, **Critic**), use its objections and answer them here, without calling it again.
3. **Ask**, alone in its question, with the page open on the table: what each option changes and costs, the objection. Keeping what is there is always one of them.
4. **Write the answer** in `Chosen` with its date. On a replacement, keep the old choice in `Before` (without a date, the day it came into git). Keeping the current option leaves an existing `Chosen` as it was, and the feature does without or goes back to `idea`.
   For a new choice in an approved or observed project, now move the table, its lines and its review into the architecture. In every case, record the answer in `Decisions` of the sheet, ending with `(answered by the user)`, and remove the point from `To decide`. Then `--save`, `--check`. `AGENTS.md` changes with the code.

## From the code

`/azimut architecture`. First check `roadmap.toml`. A feature whose id is `architecture` owns that path. Leave its sheet alone until the user agrees to another id. Move the sheet with the feature and keep the old id in its `scopes`.

With an `architecture` key, open the page and say in a few lines the drawing, each choice and what is still open. A draft resumes as in `/azimut:progress`, even if interrupted before the file was written. That keeps the single discussion for an MVP. A choice the user wants to change after approval goes through *A big change*.

Otherwise, draw it from what the project does today. If the file already exists without the key, check it against the code and finish it where it stopped. Nothing changes in the code, and nothing waits for it.

1. **Read** the code, its configuration and how it is deployed, not only what a README says of them. Large project: one reader per part. At the end of a conversion, what its reading brought back is enough: look up only what is missing.
2. **Write** `roadmap/architecture.md` as **Observed** says, then `architecture = "observed"` in `roadmap.toml`. `Against` holds the weak point, in plain words: what would happen to the user, and when ("two phones that write at once lose an entry"), only if the code shows it.
3. **Say it** : `azimut.py --save "architecture"`, `--check`, the page open, then the weak points that matter most, three at most, and what is `unknown`.
4. **Ask once** which of them become a feature. Each one wanted is an `idea`, in its part. No answer, or in autopilot: none, they stay in the file.
