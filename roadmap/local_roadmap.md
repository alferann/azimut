## Flow

1. A project whose code is public keeps `roadmap.toml`, `roadmap/` and `azimut.toml` on the disk only: git ignores them.
2. Every command of Azimut works as before, the pages too.
3. A push that would make them public is refused, with what to do.

## Already decided

By the user, on 2026-12-26, after the roadmaps of `azimut` and `tokenmaxxing` were found on public repositories (27 and 4 files):

- **Never public** : the roadmap and all that goes with it.
- **Local files, out of git** : for a project whose code is public. Set aside: a private repository for the work and a public one for the releases; everything private for good.
- **Both repositories are private since that day** : not to be opened again before this feature is built and their past commits and tags are clean.

## To decide

- What saves these files, once git does not: they would exist on one disk only.
- What git did for them: the sheet of `dev` against the one of a branch (a feature parked), the pass of the relay marked `started`, the date a feature is added, `docs(roadmap)` commits.
- The other tools: they get a copy of the last commit, which would no longer hold the sheet; `--copy` has to give it apart.
- A project whose repository is private: as before, committed, or local too?
- How a push is stopped: a pre-push hook that asks GitHub whether the repository is public, or `--check` alone.
- The past of the two repositories: history written again and pushed by force, tags included, or a new repository from a clean first commit. The old commits stay readable on GitHub by their hash after a forced push, until its support removes them.
- The images of the README that live in `roadmap/` (`paseo_projects.webp`).
