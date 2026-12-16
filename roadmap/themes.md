## Done when

- Every page exists in Neon and in Graphite, in both languages, on a phone too.
- `/azimut theme <neon|graphite>` sets the look for all projects; the switch on a page tries it for that visit and follows the links.
- A picture is worth the same in both: state colors do not change.

## Decisions

- **A theme is one CSS file** that overrides the variables and shapes of `common.css`; nothing else knows about it.
- **No font is shipped**: both looks use what the system has, the pages stay light and standalone.

## Where in the code

- `skills/azimut/graphite.css`, `common.css`, `common.js`
- `skills/azimut/azimut.py` : `THEMES`, `read_theme`
