# Choices

Part of the Azimut method. `SKILL.md`, beside this file, is read first: the sections named here (*Like this*) are there, or in the file it gives for them.

`/azimut choices` settles, for this project only, what `azimut.py` calls "New in Azimut", then shows every setting. With words after it, it changes that one.

1. **Where** : before anything else, see what is already answered elsewhere: `git show dev:azimut.toml`, and the one of each `feature/`, `fix/` or `experiment/` branch not merged into `dev`. Never ask it again.
   On `dev`, an answer that only such a branch has: `git checkout <branch> -- azimut.toml` brings it, unless `dev` has answers of its own there; then merge them by hand. Commit that, merge `dev` into the branch, and only then write other answers on `dev`: in another order, the two files conflict.
   The answers are written on `dev`. From another branch with nothing uncommitted, go to `dev` first, and come back at the end, with `dev` merged into it if it is a `feature/`, `fix/` or `experiment/` one.
   Stay on that branch when files are not committed, when `dev` is checked out in another worktree, or when its `azimut.toml` has answers that `dev` lacks; say that `dev` gets them when it is merged. On `main` or a `release/`, stop and say why.
   Staying, when `dev` has answers the branch lacks: merge `dev` into it first; with files not committed, stop there, ask nothing, and say to commit them before.
2. **Read** : `azimut.py --json` gives `settings` and `pending`, `choices.toml` all there is to choose. `settings` is null when `azimut.toml` is broken: show the line at fault and its correction, and go no further until the user agrees to it.
3. **Ask** with AskUserQuestion, one question per pending choice, four per call: its `question`, with what happens without an answer (`unanswered`), then its options in their order, the one that has `recommended = true` marked as recommended and no other, "stay as before" included, each with what it `changes`. That tool missing or in error: ask the same in the chat, end your turn there and wait. Nothing is committed meanwhile.
   An answer out of the list: with `open = true`, write it in the form the options have and say what you wrote; otherwise ask again. No answer: it stays pending.
   After `models`, unless the answer is `"session"`: a second call, one question per role, for its effort. First the one of the session (no effort written) for `build` and `test`, `high` for `review`, then others among `low`, `medium`, `high`, `xhigh`, `max`.
   `relay` names its efforts in its options; one written without effort gets the same second call, for it alone.
   For `discuss`, save only the effort (`none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`) or `"off"`. Even `none` calls the model. To show the answer, use the saved effort, which still applies if a relay is added later.
   Then call each model named, in `models` and `relay`, `session` aside, once and for real, as *Models* says but with `Say only: hello` as the whole brief. One that does not answer: say why at once, and ask whether to keep it or name another.
   `other` is written, and shown, as it is, with the tool it is in this session: `settings` gives that one, and that one is called.
   A change without options is not a question: say what changed, it is then `"seen"`.
4. **Show** each setting with its answer. An `optional` one is shown with what applies meanwhile, and asked only if the user names it; its key taken out, it is as before.
5. **Write** each answer in `azimut.toml`, "stay as before" included, above the first `[table]` unless it is one. The rest of the file stays as it is, keys Azimut does not know included. With it: the line of `AGENTS.md`, given at the top of `SKILL.md`, whenever that file exists and does not name `azimut.toml`, the line of a `Decided alone` about that choice taken out, `autopilot` taken out of `roadmap.toml` if it is the one changed.
   `azimut.py --check`, then commit these files and nothing else, `docs(roadmap): settle <ids>`, the ids of the choices.
