"""Option handling of host/install.sh, exercised through --dry-run (needs no root and changes nothing)."""

import getpass
import os
import pathlib
import subprocess

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "host" / "install.sh"


def dry(*args):
    return subprocess.run(
        ["sh", str(SCRIPT), "--user", getpass.getuser(), "--dry-run", *args],
        capture_output=True,
        check=False,
        text=True,
        env={**os.environ, "CLH_ETC": "/nonexistent"},  # never read this machine's own install
    )


def test_default_profile_is_accepted():
    r = dry()
    assert r.returncode == 0
    assert "/etc/codelikehome/profile" in r.stdout
    assert "WARNING" not in r.stderr


def test_balanced_and_workstation_accepted():
    assert dry("--profile", "balanced").returncode == 0
    assert dry("--profile", "workstation").returncode == 0


def test_docker_group_warns():
    r = dry("--profile", "balanced", "--groups", "docker") if _has_group("docker") else None
    if r is not None:
        assert r.returncode == 0
        assert "docker group" in r.stderr


def test_rejects_bad_values():
    assert dry("--profile", "bogus").returncode == 2
    assert dry("--umask", "9").returncode == 2
    assert dry("--sudo-timeout", "x").returncode == 2
    assert dry("--groups", "no-such-group-xyz").returncode == 1


def _has_group(name):
    return subprocess.run(["getent", "group", name], check=False, capture_output=True).returncode == 0


def test_gate_dry_run_lists_gate_files_and_not_the_single_unit():
    r = dry("--gate", "--profile", "workstation")
    assert r.returncode == 0
    for path in ("code-server@.service", "codelikehome-gate.service", "/etc/pam.d/codelikehome", "gate.users", "run-editor", "gate.py"):
        assert path in r.stdout
    assert "/etc/systemd/system/code-server.service" not in r.stdout
    assert "root service that checks passwords" in r.stderr


def test_gate_users_are_validated():
    assert dry("--gate", "--users", "bad name").returncode == 2
    assert dry("--gate", "--users", "no-such-user-xyz").returncode == 1
    assert dry("--gate", "--users", "root").returncode == 2


def saved(tmp_path, text, *args):
    (tmp_path / "profile").write_text(text)
    return subprocess.run(
        ["sh", str(SCRIPT), "--user", getpass.getuser(), "--dry-run", *args],
        capture_output=True,
        check=False,
        text=True,
        env={**os.environ, "CLH_ETC": str(tmp_path)},
    )


WORKSTATION = "profile=workstation\ngroups=login\numask=0022\nsudo_timeout=60\n"


def test_rerun_keeps_the_saved_profile(tmp_path):
    r = saved(tmp_path, WORKSTATION)
    assert r.returncode == 0
    assert "profile workstation, groups login, umask 0022, sudo cache 60 min" in r.stdout


def test_explicit_profile_replaces_the_saved_one(tmp_path):
    r = saved(tmp_path, WORKSTATION, "--profile", "strict")
    assert "profile strict, groups none, umask 0077, sudo cache 5 min" in r.stdout


def test_explicit_option_beats_the_saved_value(tmp_path):
    r = saved(tmp_path, WORKSTATION, "--umask", "0027")
    assert "profile workstation, groups login, umask 0027, sudo cache 60 min" in r.stdout


def test_network_is_recorded_and_kept_on_rerun(tmp_path):
    assert "network my_net" in dry("--network", "my_net").stdout
    r = saved(tmp_path, WORKSTATION + "network=my_net\n", "--profile", "strict")
    assert "network my_net" in r.stdout
    assert dry("--network", "bad name").returncode == 2


def verify(tmp_path, *args):
    (tmp_path / "profile").write_text(WORKSTATION + "network=my_net\n")
    return subprocess.run(
        ["sh", str(SCRIPT.parent / "verify.sh"), "--user", getpass.getuser(), *args],
        capture_output=True,
        check=False,
        text=True,
        env={**os.environ, "CLH_ETC": str(tmp_path)},
    )


def test_verify_uses_the_recorded_network(tmp_path):
    assert "network=my_net" in verify(tmp_path).stdout
    assert "network=other_net" in verify(tmp_path, "--network", "other_net").stdout
