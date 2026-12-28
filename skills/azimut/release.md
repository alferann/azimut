# Release

Part of the Azimut method. `SKILL.md`, beside this file, is read first: the sections named here (*Like this*) are there, or in the file it gives for them.

1. **Compare with the plan**. If the version is in `plan` of `azimut.py --json` (retired features excluded), show its goal and the features still missing. For each, ask whether to move it to a later release or wait. Save any moves with `azimut.py --save "release <x.y>"` before going on or stopping. If waiting, stop with the next command. Say which features delivered for later releases will go out too.
2. **Release** : `--check` clean, branch `release/x.y`, pre-production checks, user's go, merge `--no-ff` into `main` (pull request
   if the repository works that way), annotated tag `vX.Y`, merge `main` back into `dev`, delete the branch. The tag message is what the Versions view shows: one line,
   then a few, in the project's language, on what changes for the user, not the commits (`git tag -a v1.2 -m "<line>" -m "<details>"`). Then one question to
   yourself: did the method slow this release down or let something through? If so, propose one change to it.
3. Keep the `[[release]]` in the file. Its tag takes it out of the plan. With none left, offer to draw the next ones (*roadmap.toml*).
