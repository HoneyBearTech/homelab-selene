# Plan: selene-grep-race

## What Sean asked for

"Fix the PRs, stacking where possible" - here, Renovate's pull request #46
("update minor and patch dependencies"), whose "Checks + tests" check fails.

## What we found

- #46 moves the shell-script checker (ShellCheck) from 0.11 to 0.12. The new
  version adds a warning, and it flags 6 lines in two scripts. Nothing else in
  #46 fails, and `main` itself passes every check.
- The warning is real: these scripts run with `pipefail`, so a line like
  `list | grep -q name` can report "not found" when the name *was* found (the
  list command gets cut off early and counts as failed). In `scripts/restore.sh`
  line 91 that could let a restore write into a folder that backups skip.
  The other 5 lines are in `scripts/smoke-test.sh`, the CI stack test.
- The fix is the form `scripts/lib.sh` line 69 already uses: give `grep` the
  text directly (`grep -q name <<<"$list"`) instead of through a pipe.
- #46 also changes workflow files, which the team may not push, so we fix
  `main` and let Renovate carry #46 on top of it, rather than combining both
  in one branch.

## What we'll change

1. Remove the race on 7 lines. In each, `grep` gets its text directly instead
   of through a pipe, the form `scripts/lib.sh` line 69 already uses:
   - where the text is already in a variable (`scripts/smoke-test.sh` lines 225
     and 231, `scripts/smoke-stack.sh` line 21):
     `grep -qx uptime-kuma <<<"$stack_services"`;
   - where it comes from a command (`scripts/restore.sh` line 91,
     `scripts/smoke-test.sh` lines 325, 327 and 451): the command's output is
     collected in full first, `grep -qxF -- "$2" <<<"$(skipped_mounts "$id")"`.
   Line 325 keeps its `!` ("not found"). `smoke-stack.sh` line 21 isn't flagged
   by the checker (the file doesn't set `pipefail` itself), but it runs inside
   `smoke-test.sh`, which does, so it has the same race. Nothing else in the
   scripts changes.
   Check: `make lint` passes with ShellCheck 0.11 (today's pin) and with 0.12
   installed separately for the check (the pin itself stays for #46 to bump);
   `make test` and `make check` pass.
2. A test for the restore check: CI's smoke test never has a service that
   backups skip, so the "refuse to write it" branch of `restore.sh` line 91
   never runs there. Add a test in `tests/` with the repo's fake Docker
   (`tests/fake_docker.py`, as `tests/test_deploy_lock.py` does) showing that a
   restore refuses a mount labelled as skipped and accepts one that isn't. If the
   fake Docker can't reach that function, say why in the PR instead.
3. `CHANGELOG.md`, under Unreleased / Fixed: one line saying the restore check
   for folders that backups skip can no longer be fooled by the race.
4. Record the job in `docs/`: the pass map (what shipped, the PR) and the
   decisions log (fix `main` first and let Renovate carry #46, rather than
   editing #46 or holding the checker at 0.11).

## What happens after you approve and merge

- The fix reaches the server within about 2 minutes (only `restore.sh`
  changes there; no container restarts).
- Renovate then refreshes #46. Once its checks pass it **merges and deploys
  by itself**, as the repo already allows: the socket-proxy container moves
  from 3.4.9 to 3.4.11 (upstream notes list only package updates). Approving
  this plan means you're fine with that. If Renovate doesn't refresh #46 on its
  own, we tick its "rebase" box.

## Who's on it

Engineer, QA, Security Officer, Auditor, second security review (the change
touches shell scripts used for restores).

## Risks

- `smoke-test.sh` can't be run on this machine (it starts the whole stack);
  CI's "Stack smoke test" on the fix PR runs it. It only covers the
  "not skipped" case of the restore check, hence the test in step 2.
- #46 deploys unattended after the fix, as above.

## Out of scope

- Holding ShellCheck at 0.11 (that would hide the race, not fix it).
- Other repos built from the same template that may hit the same warning
  later.
- Adding a guidelines file for agents to this repo (it has none); offered
  separately.
