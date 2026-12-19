# Nick's personal AutoGPT mainline

`mainline` combines upstream `dev` with the branches listed in
`.github/personal-mainline.json`. It is the default branch of `ntindle/autogpt`.

- `personal/tasks` contains the Tasks workspace and task-directed agent work.
- `personal/orgs` (organizations, teams, and scoped resources) moved to
  `Significant-Gravitas/AutoGPT` on 2026-12-07 and lands into `dev` there in
  steps. Since 2026-12-19 it isn't listed in the manifest: its work reaches
  `mainline` only through `dev`.

A plain name in the manifest is a branch on this fork. An entry with a
`repository` is a branch that lives in that repository.

The recurring T3 Code task fetches upstream `dev`, merges it into each listed
fork branch, validates the changes, and merges the branches into the existing
`mainline` in manifest order. A branch that lives in another repository is
fetched from there and merged into `mainline` as it is: the task doesn't merge
`dev` into it or push it. Updates use ordinary merge commits and fast-forward
pushes to this fork. Integration fixes and other commits already on `mainline`
remain in its history. A failed check or unresolved conflict leaves the
published branch at its last validated commit and is reported in the task
thread.

Add future installable AutoGPT and release branches to the manifest when they
are ready to participate. Keep release configuration on its own branch until
then. The sync task does not deploy containers, publish releases, or change
upstream branches.

Work uses isolated worktrees so the primary checkout and parked development
worktrees retain their current changes. Run the repository's relevant lint,
type, migration, and regression checks before publishing an update. Verify that
upstream `dev` is an ancestor of each updated fork branch and that every listed
branch, including one in another repository, is an ancestor of the resulting
`mainline`.
