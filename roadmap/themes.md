## Done when

- Every page exists in Neon and in Eclipse, in both languages, on a phone too.
- `/azimut theme <neon|eclipse>` sets the look for all projects; the switch on a page tries it for that visit and follows the links.
- A picture is worth the same in both: state colors do not change.

## Decisions

- **A theme is one CSS file** that overrides the variables and shapes of `common.css`; nothing else knows about it.
- **The wide font is inside the page** (Archivo, 14 KB): the pages stay standalone and work offline.

## Where in the code

- `skills/azimut/eclipse.css`, `common.css`, `common.js`
- `skills/azimut/azimut.py` : `THEMES`, `read_theme`
