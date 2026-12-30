# Choices

Part of the Azimut method. `SKILL.md`, beside this file, is read first: the sections named here (*Like this*) are there, or in the file it gives for them.

`/azimut choices` settles, for this project only, what `azimut.py` calls "New in Azimut", then shows every setting. With words after it, it changes that one.

1. **Read** : `azimut.py --json` gives `settings` and `pending`, `choices.toml` all there is to choose. `settings` is null when `azimut.toml` is broken: show the line at fault and its correction, and go no further until the user agrees to it.
2. **Ask** with AskUserQuestion, one question per pending choice, four per call: its `question`, with what happens without an answer (`unanswered`), then its options in their order, the one that has `recommended = true` marked as recommended and no other, "stay as before" included, each with what it `changes`. That tool missing or in error: ask the same in the chat, end your turn there and wait. Nothing is written meanwhile.
   An answer out of the list: with `open = true`, write it in the form the options have and say what you wrote; otherwise ask again. No answer: it stays pending.
   After `models`, unless the answer is `"session"`: a second call, one question per role, for its effort. First the one of the session (no effort written) for `build` and `test`, `high` for `review`, then others among `low`, `medium`, `high`, `xhigh`, `max`.
   `relay` names its efforts in its options; one written without effort gets the same second call, for it alone.
   For `discuss`, save only the effort (`none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`) or `"off"`. Even `none` calls the model. To show the answer, use the saved effort, which still applies if a relay is added later.
   Then call each model named, in `models` and `relay`, `session` aside, once and for real, as *Models* says but with `Say only: hello` as the whole brief. One that does not answer: say why at once, and ask whether to keep it or name another.
   `other` is written, and shown, as it is, with the tool it is in this session: `settings` gives that one, and that one is called.
   A change without options is not a question: say what changed, it is then `"seen"`.
   In a project new to Azimut (`azimut:new`, `azimut:convert`), it is `"seen"` without a word: that project never worked otherwise. There, a go on the rest is not an answer to these questions, and with nothing to write, no file.
3. **Show** each setting with its answer. An `optional` one is shown with what applies meanwhile, and asked only if the user names it; its key taken out, it is as before.
4. **Write** each answer in `azimut.toml`, "stay as before" included, above the first `[table]` unless it is one. The rest of the file stays as it is, keys Azimut does not know included. With it: the line of a `Decided alone` about that choice taken out, `autopilot` taken out of `roadmap.toml` if it is the one changed.
   `architecture` answered with "Draw it" is not written: draw it once the others are (*From the code* in `architecture.md`), and `roadmap.toml` says it is settled.
   Then `azimut.py --save "settle <ids>"`, the ids of the choices, and `--check`.
   The line of `AGENTS.md` given at the top of `SKILL.md`, when it is missing there, is committed alone, `chore: AGENTS.md names azimut.toml`, on `dev` or the work branch checked out. On `main` or a `release/`, or when that file has changes not committed, leave it for later and say so.
