"""scripts/restore.sh and the mounts a service excludes from backups: it refuses to write one.

Each test runs restore.sh against tests/fake_docker.py with a backup of one service's /config and answers its
confirmation with "no", so nothing is ever stopped or written: the check has passed when the mount is listed for
replacement, and failed when restore.sh refuses before listing it.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RESTORE = Path(__file__).parent.parent / "scripts" / "restore.sh"
FAKE = Path(__file__).parent / "fake_docker.py"
BASH = shutil.which("bash") or "/bin/bash"
LABEL = "org.honeybeartech.selene.backup.skip"


def restore(tmp_path: Path, skipped: str) -> subprocess.CompletedProcess[str]:
    """Run restore.sh on a backup of app's /config, with `skipped` as app's skip label."""
    backup = tmp_path / "backup"
    backup.mkdir()
    (backup / "app--config.tar.gz").write_bytes(b"an archive\n")
    (backup / "MANIFEST").write_text("app--config.tar.gz\tapp\t/config\n", encoding="utf-8")
    (backup / "SHA256SUMS").write_text(
        "".join(
            f"{hashlib.sha256((backup / name).read_bytes()).hexdigest()}  {name}\n"
            for name in ("app--config.tar.gz", "MANIFEST")
        ),
        encoding="utf-8",
    )
    state = tmp_path / "state.json"
    state.write_text(
        json.dumps({"services": {"app": {"state": "running"}}, "labels": {LABEL: skipped}, "log": []}),
        encoding="utf-8",
    )
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    docker = bin_dir / "docker"
    docker.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FAKE}" "$@"\n', encoding="utf-8")
    docker.chmod(0o755)
    (tmp_path / "empty.env").touch()
    env = {
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "HOME": "/nonexistent",
        "FAKE_DOCKER_STATE": str(state),
        # Never a real pull agent's lock, never the checkout's real settings.
        "HOMELAB_PULL_STATE_DIR": str(tmp_path / "homelab-pull"),
        "COMPOSE_ENV_FILES": str(tmp_path / "empty.env"),
    }
    # S603: fixed argv, no shell.
    return subprocess.run(  # noqa: S603
        [BASH, str(RESTORE), str(backup)],
        env=env,
        input="no\n",
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


@pytest.mark.parametrize("skipped", ["/config", "/media, /config"])
def test_a_mount_excluded_from_backups_is_refused(tmp_path: Path, skipped: str) -> None:
    out = restore(tmp_path, skipped)
    assert out.returncode == 1
    assert f"error: app excludes /config from backups ({LABEL}); refusing to write it" in out.stderr
    assert "This replaces everything in:" in out.stdout
    assert "app /config:" not in out.stdout
    assert "Nothing changed." not in out.stdout


# A path that only contains an excluded one, or is contained in it, is another path.
@pytest.mark.parametrize("skipped", ["", "/media", "/config/cache, /conf"])
def test_a_mount_that_isnt_excluded_is_accepted(tmp_path: Path, skipped: str) -> None:
    out = restore(tmp_path, skipped)
    assert "refusing to write it" not in out.stderr
    assert "  app /config: /srv/app/config\n" in out.stdout
    assert out.stdout.endswith("Nothing changed.\n"), out.stderr
    assert out.returncode == 1  # the answer was "no"
