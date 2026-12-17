## Flow

1. In Paseo's sidebar, each workspace shows where its feature stands: `2/5`, or a warning when a decision waits for me.
2. I press **Azimut** at the top of the sidebar: all my projects, what is being built, what comes next.
3. I press a project: its workspace opens on the Azimut tab.

## Done when

- The badge is right for every workspace with a roadmap, and absent from the others.
- The page lists the projects Paseo knows on this machine, and opens the workspace of the one I press, or creates it.
- Same widths, colors and touch rules as the project page.
- Twenty workspaces do not slow the sidebar down: one request for all the badges.

## Decisions

- **The projects of Paseo, not a folder**: Paseo already knows them, nothing to configure. One machine at a time, the one selected in Paseo.
- **A badge says one thing**: a decision to make comes before the steps done; nothing in progress, no badge.
- **Read from `azimut.py --json`**, which already gives steps, open points and state.

## Edge cases

- A project with a broken `roadmap.toml` is listed with its error, as in the browser.
- The same project on the PC and the VPS: two copies, two lines, never merged.

## Where in the code

- `skills/azimut/azimut.py` : `write_all`, `summarize`; `skills/azimut/projects.html`
