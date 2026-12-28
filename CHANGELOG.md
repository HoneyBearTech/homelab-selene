# Changelog

All notable changes to homelab-selene are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- The scheduled backup waits while USAS runs a playbook instead of stopping it mid-run: `scripts/backup-stack.sh`
  counts a web UI run whose record says `running` and an `ansible-playbook` process in the container. It looks
  again every `BACKUP_BUSY_INTERVAL` seconds (60) and, after `BACKUP_BUSY_TIMEOUT` (14400), fails without stopping
  anything. The smoke test checks both kinds of run against the real image. `scripts/scheduled-backup.sh` runs any
  stack's `backup_busy` from `scripts/backup-stack.sh` this way.

### Changed

- Renovate may open its weekly updates during the whole of Monday instead of only before 06:00
  America/Chicago, a window its runs could miss. New major versions of the Compose images no longer merge by
  themselves: Renovate opens the pull request and the maintainer merges it.
- Renovate merges its pull requests once every required check has passed, after a three-day wait for new
  versions; USAS stays manual.
- USAS 0.9.0 (from 0.8.1): the Defaults and Run pages show the SSH keys a run will put on the servers and a real
  run needs **These are my keys** ticked; fleet updates hand a cluster's API address to another server before
  rebooting its holder; refreshed OS and k3s catalogs. It adds `/data/keys/servers.json` (fingerprints only) and
  rewrites nothing else in `/data`; the container's user, port and health check are the same.
- USAS's repository is now `HoneyBearTech/usas`, and 0.9.0 is the first image signed by its release workflow
  under that name: the cosign checks in [upgrading.md](docs/upgrading.md#upgrading-usas) and
  [verifying-releases.md](docs/verifying-releases.md) accept either name.
- USAS 0.8.1 (from 0.8.0): a Kubernetes cluster's servers may mix OS families (kube-vip runs per server), the
  Servers page has Extra disks and Spread group fields, new VMs are tagged with their Proxmox node, and VMs are
  created one at a time. The container's user, port, `/data` layout and health check are the same.
- USAS 0.8.0 (from 0.7.0): builds k3s clusters from inventory groups, upgrades them one node at a time,
  drains Kubernetes members during fleet updates, and edits clusters in the web UI. Nothing changes for servers
  outside a `k8s_*` group, and the container's user, port, `/data` layout and health check are the same.
- USAS 0.7.0 (from 0.6.0): installs from the vendors' cloud images (Ubuntu, Debian and the RHEL family), an
  updates playbook with its own page and schedules, and new variable names (`servers`, `firewall_*`), with the old
  ones still read until 1.0. Its scheduled update runs keep a run record and an `ansible-playbook` process, as the
  web UI's runs do, so the scheduled backup waits for them too.

### Fixed

- The scripts no longer pipe a listing into `grep -q` while `pipefail` is on, which the updated shell checker
  (ShellCheck 0.12) flags as a race: a listing cut off early could count as a failed command. The smoke test's checks
  could be hit by it; the restore check for folders that backups skip already ignored such a failure, and now has
  tests.

## [0.1.0] - 2026-10-26

### Added

- The stack for Selene, a dedicated Ubuntu Server 26.04 (amd64) host: USAS 0.6.0, the web UI of
  ubuntu-server-auto-setup, with autoheal behind a filtering socket proxy. Every image is pinned by tag and digest,
  every service drops every capability and can't gain privileges, and has a health check. USAS runs as uid 10001
  with a read-only root filesystem, keeps everything in `CONFIG_ROOT/usas/config`, and is published only on
  `USAS_BIND_ADDRESS:8080`, for the reverse proxy that serves it over HTTPS at `USAS_PUBLIC_URL`
  (`USAS_TRUSTED_PROXIES`).
- The settings `TZ`, `CONFIG_ROOT`, `USAS_BIND_ADDRESS`, `USAS_PUBLIC_URL` and `USAS_TRUSTED_PROXIES`
  (`.env.example`).
- The tooling shared by the homelab's stacks: the policy check, backup and restore scripts, the pull agent's deploy
  lock, the scheduled backup with its systemd units, the smoke test, CI, the image scan and signed releases.
- An encrypted copy off the host for the scheduled backup: with `BACKUP_AGE_RECIPIENT` (an age public key) in
  `backup.env`, only `backup.tar.age` and its `SHA256SUMS` leave the host, and only the private key's holder can
  read them (`age -d -i <key> backup.tar.age | tar -x`). Needs `age` on the host. The smoke test checks that only the
  archive leaves, that the key opens it into the backup `scripts/restore.sh` reads, and that another key doesn't.

- Documentation for the host: the `DOCKER-USER` firewall rule that lets only the reverse proxy reach USAS (Docker's
  published ports bypass UFW), passkeys and **Require a passkey** behind the proxy, and moving an existing USAS's
  data here ([installing.md](docs/installing.md)).

### Security

- USAS is excluded from Dependabot's auto-merge, rebuilds included: a new USAS can change how it creates VMs and
  what its baseline does to them, so it is bumped by hand after checking its cosign signature by digest
  ([upgrading.md](docs/upgrading.md#upgrading-usas)). autoheal's and the socket proxy's updates still merge
  automatically once every required check passes.

[Unreleased]: https://github.com/HoneyBearTech/homelab-selene/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/HoneyBearTech/homelab-selene/releases/tag/v0.1.0
