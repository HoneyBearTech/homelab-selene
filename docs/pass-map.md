# Pass map

A short record of each piece of work on homelab-selene: what shipped, or what a
review found, and where to look. Newest first. The reasons behind the choices
are in the [decisions log](decisions-log.md).

## 2026-12-28: `selene-grep-race`

The scripts no longer pipe a listing into `grep -q` while `pipefail` is on, which
ShellCheck 0.12 (Renovate's #46) flags as a race: 7 lines in `restore.sh`,
`smoke-test.sh` and `smoke-stack.sh` give `grep` its text directly, and the
smoke test's three checks that search a command's output now stop if that
command fails. A new test covers the restore check that refuses folders
backups skip. Plan #50, work in the pull request for `team/selene-grep-race`.

## 2026-12-17: `actionlint-ubuntu-26`

`.github/actionlint.yaml` lists `ubuntu-26.04` as an accepted runner name, so
Renovate's #41 (the move to the Ubuntu 26.04 runner) no longer fails the workflow
lint: actionlint 1.7.12, the newest release, doesn't know the name yet. Only that
name is accepted and no rule is turned off. Remove it once actionlint knows it.

## 2026-12-16: `renovate-all-monday`

Renovate's schedule is all of Monday instead of before 06:00 America/Chicago,
because its hosted runs come only every few hours and missed the window. It
had opened no update pull request here since it was set up. New major versions
of the Compose images wait for the maintainer to merge them.

## 2026-11-20: `renovate-automerge`

Renovate merges its pull requests itself once every check passes, majors
included; new versions wait 3 days, security fixes and image rebuilds don't. The
server-setup image stays manual (its own pull request). `platformAutomerge` is
true. (#28)
