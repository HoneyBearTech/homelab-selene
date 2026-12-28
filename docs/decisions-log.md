# Decisions log

Why things are the way they are: each entry gives the decision, the reason and
what was turned down. Newest first. What shipped is in the [pass
map](pass-map.md).

## 2026-12-28: fix `main` first, and let Renovate carry the checker update

Job `selene-grep-race` (plan #50).

**Decision.** Renovate's #46 failed on ShellCheck 0.12's new warning (SC2337). We fixed the
flagged lines on `main` and left #46 to Renovate, which refreshes it and merges it once its checks
pass (socket-proxy 3.4.9 to 3.4.11 deploys then, as the repo already allows). Where the text
comes from a command, its output is saved with its exit status checked, then searched.

**Why.** #46 also changes workflow files, which the team doesn't push, so a combined branch
wasn't possible; and the warning points at a real race in the smoke test.

**Turned down.** Holding ShellCheck at 0.11 (hides the race instead of fixing it); `grep -q x <
<(cmd)` (the command still runs in the background and its failure is ignored).

**Review findings.** The build showed that `restore.sh`'s check never had the race: its listing
already ignores a cut-off (`label_paths` ends in `|| true`), so the plan's and the first changelog
wording's "a restore could write into a skipped folder" was corrected. Fixed: the here-string form
dropped the exit status of the command it searched on three smoke-test lines. Accepted: those
captures now run for every candidate, which the current stack can't trip (only one target qualifies,
and each was written to just before).

## 2026-12-16: Renovate gets all of Monday, and app majors wait

Job `renovate-all-monday`.

**Decision.** Renovate's `schedule` covers the whole of Monday instead of before 06:00
America/Chicago. New major versions of the Compose images are no longer merged by Renovate
(`automerge` is false for them); their pull requests wait for the maintainer. This replaces the
earlier decision to merge majors automatically.

**Why.** A schedule only says when Renovate may open pull requests; the hosted app decides when it
runs, every few hours for an active repository and about once a day for one where no Renovate pull
request has merged yet. A window of a few hours was missed, in some weeks or every week, and the
updates stayed on the Dependency Dashboard as "Awaiting Schedule". With the window fixed, the
waiting majors would otherwise have merged unattended, and a major can migrate data one way.

**Turned down.** No schedule at all: updates would arrive, and deploy, on any day instead of once a
week.

## 2026-11-20: Renovate merges its own pull requests

Job `renovate-automerge` (#28).

**Decision.** Renovate merges its pull requests itself once every check passes,
majors included; new versions wait 3 days, security fixes and image rebuilds
don't, on the model homelab-atlas already uses. Kept manual: the server-setup
image stays manual (its own pull request). `platformAutomerge` is true.

**Why.** The owner asked for every repo with Renovate to merge its updates
automatically (2026-11-20) and chose this model, majors included, over keeping
majors manual.

**Not done.** Repository settings and branch rules (owner only) and workflows
are unchanged. A group merges automatically only when every update in it may, so
each manual exception gets its own pull request.

**Review findings.** Fixed: stale docs that still promised a manual review or
named Dependabot, and (where it applied) exceptions that sat inside the update
group. None declined.
