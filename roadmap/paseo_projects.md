## Flow

1. In Paseo's sidebar, each workspace shows where its feature stands: `2/5`, or a warning when a decision waits for me.
2. I press **Azimut** at the top of the sidebar: all my projects, what is being built, what comes next.
3. I press a project: its workspace opens on the Azimut tab, created if it has none.

## Decisions

- **The projects of Paseo, not a folder**: Paseo already knows them, nothing to configure. One machine at a time, the one selected in Paseo.
- **A badge says one thing**: a decision to make comes before the steps done; nothing in progress, no badge. A feature in progress without `Steps` says "in progress".
- **The feature of the branch speaks for its workspace**, even to say nothing when it is not in progress. On a branch without one, like `dev`, it is the one of the project that waits for a decision, else the first in progress, as in `/azimut:progress`. An idea with open questions does not count: it waits for a discussion, not for an answer.
- **Read from `azimut.py --json --folders`**, one call for all the folders: the rule of the badge is in Python, next to the one of `--progress`. `--stdout --folders` gives the page, the one of `/azimut all`, with the projects of Paseo in place of those of a folder.
- **One request for all the badges, every minute**, and when an agent starts or ends its turn. The rows count from the last answer, not from the moment they appeared, otherwise each one would ask at its own time. What happens during a request is read by a second one. 22 workspaces: one request, 3 s on a machine with two cores, without holding up the sidebar.
- **What made a large project slow was comparing the scope of each commit with each feature**: each scope is now compared once. 3,500 commits and 224 features: 0.8 s in place of 2.3 s, in the browser too.
- **Pressing a project asks Paseo to open its folder**: it finds the workspace of that folder, or creates it. A project that only has worktrees gets a workspace on its main folder, the one the page has read.
- **Security: the page is made from roadmaps anyone may have written, so it is not believed.** It stays in the closed frame of Paseo, and can only ask for a folder to be opened, a command to be copied, or a look. The machine opens a folder only if Paseo already has it as a project, compared as written. The badges and the page take no path from the app.
- **Security: one project cannot hide the others.** Each is read in a process of its own, from plain files of 5 MB at most, for a summary of 500,000 characters at most, and on Linux with 512 MB of memory. The process that gathers them stops reading at the same size. It has 8 s, less when there are many, so that some time is left for the last one, and the git it started stops with it. One that fails shows its error. That costs 1 to 2 s for 22 workspaces.
- **Not protected**: git runs in every folder Paseo knows, with the rights of the user, without locking the index. A sheet that is a link to another text file is still followed (`safe_roadmap`). Who can reach the daemon of Paseo can do more without Azimut.

## Edge cases

- A project with a broken `roadmap.toml` is listed with its error, as in the browser, and has no badge.
- A project without a roadmap, or with a broken one, opens too: its tab says what to do.
- More than 40 features: the progress shows one bar for each state, one mark for each feature would be too thin to see.
- A project whose folder is gone is not listed. Gone since the page was read, pressing it says so.
- Two projects pressed in a row: the last one opens.
- The machine no longer answers: the last page stays, Paseo itself says that the machine is offline.
- A workspace just created: its badge is asked at once, without waiting for the minute.
- A command pressed on the page of all projects is copied: there is no agent on screen to write it to.
- A box to tick counts as a step wherever it is in the sheet, as on every page of Azimut.
- The same project on the PC and the VPS: two copies, two lines, never merged.

## Where in the code

- `skills/azimut/azimut.py` : `badge`, `read_folders`, `read_apart`, `run_apart`, `render_folders`, `render_all`; `skills/azimut/projects.html`
- `paseo/server/projects.ts` : what Paseo knows, read together, and the only folders that open
- `paseo/client/badge.tsx`, `projects.tsx` : the badge and the page; `page.tsx` : the frame and its look, shared with the tab of a project
- `paseo/client/shared_query.ts`, `fresh.ts` : one request for everyone, and when it is asked again
- `skills/azimut/test_azimut.py` : `check_badge`, `check_folders`, `check_hostile_projects`; `test_widths.py` : the page at every width; `projects.test.ts`, `shared_query.test.ts`

## Reviews

- correctness, codex/gpt-6.3-astra high: 11 reported, 11 true
- correctness, codex/gpt-6.3-astra high, second reading: 7 reported, 7 true
- correctness, codex/gpt-6.3-astra high, third reading: 5 reported, 4 true
- correctness, codex/gpt-6.3-astra high, fourth reading: 3 reported, 2 true
- security, claude-opus-5-5: 4 reported, 4 true
- security, claude-opus-5-5, second reading: 3 reported, 3 true
- security, claude-opus-5-5, third reading: 1 reported, 1 true
- security, claude-opus-5-5, fourth reading: 1 reported, 1 true
- security, claude-opus-5-5, fifth reading: 0 reported, 0 true
