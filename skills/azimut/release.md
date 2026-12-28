# Release

Part of the Azimut method. `SKILL.md`, beside this file, is read first: the sections named here (*Like this*) are there, or in the file it gives for them.

1. **Compare with the plan** : when `roadmap.toml` has a `[[release]]` for this version, show its goal and its features not delivered. For each, ask the user: moved to a later release (its `release` changes), or awaited (stop here, with its next command). A feature delivered for a later one leaves with this one: say which.
2. **Release** : `--check` clean, branch `release/x.y`, pre-production checks, user's go, merge `--no-ff` into `main` (pull request
   if the repository works that way), annotated tag `vX.Y`, merge `main` back into `dev`, delete the branch. The tag message is what the Versions view shows: one line,
   then a few, in the project's language, on what changes for the user, not the commits (`git tag -a v1.2 -m "<line>" -m "<details>"`). Then one question to
   yourself: did the method slow this release down or let something through? If so, propose one change to it.
3. `azimut.py --save "release <x.y>"` if the roadmap changed. The `[[release]]` stays in the file: its tag takes it out of the plan. None left to come: offer to draw the next ones (*roadmap.toml*), a no changes nothing.
