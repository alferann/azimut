## Flow

1. In a Paseo workspace, I open the **Azimut** tab, or put it in the side panel next to my agent.
2. It is the page I know, in Paseo's colors, light or dark.
3. I open a sheet and press its command: it is written in the prompt of my agent, not sent. I read it, I press Enter.
4. The agent works; the page follows, without losing the view or the sheet I had open.
5. After a `/clear`, Paseo's search has **Azimut: next command**, which writes the right one.

## Done when

- The Azimut tab opens in a workspace and in the side panel, on the PC and on the VPS, each reading its own copy of the project.
- **At 280, 320, 390, 480, 640, 800 and 1120 px**, nothing overflows, no text is cut without a way to read it, and every view works: overview, timeline, versions, sheet, commands.
- Dragging the divider or turning the phone redraws the page at once, without reloading it.
- On a touch screen, everything that can be pressed is at least 44 px high.
- By default it follows Paseo's theme; Neon, Graphite and the other language are one press away, and the choice is kept. In Paseo's theme, a contrast of at least 4.5 for text and states, in light and in dark.
- A command goes to the agent on screen without being sent. With no agent on screen, it is copied and a message says so.
- A refresh keeps the view, the open sheet and the scroll position. Nothing moves when nothing changed.
- No roadmap, no Python 3.11, or a broken `roadmap.toml`: the tab says what is wrong and what to do.
- In the browser, the page is the same as before, apart from the narrow widths, which improve there too.
- `/azimut-pane` is gone, with its code, its tests, its types and its mentions.

## Decisions

- **The real page in Paseo's `HtmlFrame`**, not a second one written for Paseo: one page to maintain. Tried on 17 December 2026 with Paseo 0.21.5:
  it runs as it is, in 90 ms, at 1120 and 390 px. `DocumentFrame` was set aside, it blocks scripts.
- **The frame refuses navigation and the clipboard** (tried: the theme switch leaves a blank page). In Paseo, the page has no link
  to all projects, and sends its theme, its language and its commands to the plugin as messages. It knows where it is from `data-paseo-platform`, set by Paseo.
- **Three themes in Paseo: Paseo by default, Neon, Graphite.** The button at the top of the page goes from one to the next, as in the browser. Without it, the
  tab was stuck in the theme of the browser. The choice is kept on each device, for all projects: a phone can have another one than the computer.
- **The language button is there too**, and its choice is kept the same way. Until it is pressed, the page follows `/azimut lang`.
- **The Paseo theme only exists in Paseo**: the plugin adds one style block to the page. `azimut.py` and `/azimut theme` know nothing about it. The state colors keep
  their hue, as in every theme, darker on a light background.
- **The page adapts to the width of its frame, not of the window**: a side panel on a large screen is as narrow as a phone. One set of rules serves both, and the browser.
- **Under 520 px, the timeline puts each name above its line**: at 320 px, the column of names takes more than half the width and leaves a sliver of chart.
- **On a narrow sheet, the state and the command come first**, under the title, not below the whole text, several screens down.
- **Written, never sent**: same rule as the pane had. Only a text starting with `/azimut`, on one line, without control characters, is written, whether it comes from the page or from the search:
  anyone may have written the roadmap.
- **The command replaces what is in the prompt**, as the pane did: a command only works at the start of a prompt. The cursor goes to its end, ready for the
  part left to type (`/azimut idea `).
- **The agent on screen is the one whose tab is shown**: the focused one first, then the first pane that shows one. An agent in a tab behind does not count:
  a command written where nobody looks would be sent later by mistake.
- **"Azimut: next command" needs an agent on screen too**, and says so when there is none: from Paseo's search, a plugin can only show an error, not "copied".
- **Same repository, in `paseo/`**, installed with `paseo plugin install github:alferann/azimut:paseo`. Paseo keeps the whole checkout (tried), so the plugin runs the
  `azimut.py` next to it: the tab and its script are always the same version. A plugin does not know its own folder (tried): it reads it from `plugins.azimut.path` in Paseo's `config.json`.
- **A tab that is behind is said, by the Azimut of Claude Code**: the two copies are updated apart, and an old tab cannot show what an update brought, not even its box "New in Azimut".
  At the start of a session and in `/azimut:progress`, with the command; the user runs it, since it installs code that runs without a sandbox. Nothing is said of a plugin turned off, or installed from a folder of the user, which Paseo cannot update.
- **The messages of the tab follow Paseo's language**, not Azimut's: when Python is missing, `azimut.py` is not there to say which one was chosen.
- **Refresh when an agent starts or ends its turn, and every 20 s while the tab is visible**: cheap, and it also catches a commit made in a terminal.
- **A page that changed is loaded again, then put back in its place**: the page tells the plugin its view, its sheet, its scroll and what is unfolded, the plugin gives them back
  in `data-place`. Redrawing in place would be a second way to draw everything. The same text is not loaded again, so nothing moves. The place is kept in
  the tab: it is still there after the app restarts.
- **The terminal pane goes**: the tab replaces it, 240 lines less. Those who use Azimut without Paseo keep the page and `/azimut:progress`.

## Edge cases

- The plugin runs outside any sandbox, on the machine of the daemon: it only reads, without locking the git index, since the agent may be committing. It takes the id of a workspace, never a path.
- A roadmap that is not in UTF-8, or with a number as an id, counts as broken too: the tab says what to write instead.
- The frame of Paseo may have no size while the page is read: it goes back to its place once it has one.
- Until a language is chosen with the button, it is the one set on the machine that runs the daemon, so it may differ between the PC and the VPS.
- The agent on screen is not Claude Code: the command is still written, but only Claude Code knows `/azimut`.
- The phone app is older than the daemon and has no `HtmlFrame` (before 0.20): the tab asks to update it.

## Out of scope

- All projects and the badge in the sidebar: `paseo_projects`.
- The public registry of Paseo plugins: once it has been used for a while.

## Where in the code

- `skills/azimut/common.css`, `project.html` : widths, `drawTimeline`, `tell` and `start` for the place; `common.js` : `copier`, `choose`
- `skills/azimut/test_widths.py` : opens the page in Chrome at every width, with a mouse and a finger, then as Paseo would
- `paseo/server/page.ts` : finds and runs `azimut.py`, tells the problems apart; `paseo/client/panel.tsx` : the tab and its refresh; `messages.ts` : its texts
- `skills/azimut/azimut.py` : `paseo_behind` compares the two copies
- `paseo/client/prompt.ts` : the agent on screen, the command written, what the page may say; `paseo/index.client.tsx` : the search entry
- `paseo/client/look.ts` : the Paseo theme, the chosen language; `look.test.ts` : its contrast in each theme of Paseo; `shared/look.ts` : the choice, kept on the device
- `paseo/server/page.test.ts` : the page and each problem, `npm install && npm test` in `paseo/`
