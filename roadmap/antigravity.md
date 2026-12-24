## Done when

- Installed with `agy plugin install`, the skills run on a project without Claude Code, `git commit` included.
- `agy plugin validate` finds no error.
- `AGENTS.md` is read by Antigravity, seen for real. Azimut then stops creating `GEMINI.md`, which only the old Gemini CLI still needs.

## Edge cases

Tried on agy 1.6.4, before any work:

- The plugin installs, converted from the one of Claude Code. `${CLAUDE_SKILL_DIR}` is not replaced; the model finds the folder by itself.
- Only the first 24,000 bytes of a skill are loaded: settled by the first step of `other_harnesses`.
- `critic` and `reviewer` are skipped: `tools: Read, Grep, Glob` must be a list, with the names of Antigravity (`read_file`).
- The hook says nothing: it runs from the folder of the plugin, the project is in `cwd` of its standard input, and the answer expected is `injectSteps`. Nothing runs after a compaction.
- It has `ask_question` and `invoke_subagent`, which takes a model (`inherit`, `flash_lite`, `flash`, `pro`) but no effort.
- Not tried: commands and commits. Without a terminal it refuses every command, so this needs a session with the user.
