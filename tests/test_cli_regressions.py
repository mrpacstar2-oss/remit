"""Regressions: cp1252 console crash, cross-drive relpath crash, silent pass when no policy is checked."""
import os
import shutil
import subprocess
import sys

from remit import project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INVOICES = os.path.join(ROOT, "examples", "invoices")


def _run(args, cwd, **env):
    e = dict(os.environ)
    e.pop("PYTHONUTF8", None)
    e.update(env)
    return subprocess.run([sys.executable, "-m", "remit", *args], cwd=cwd, env=e,
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def test_check_survives_cp1252_console():
    r = _run(["check", "invoices.rmt"], INVOICES, PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
    assert r.returncode == 0, r.stderr
    assert "Traceback" not in r.stderr
    assert "call(s)" in r.stdout


def test_load_survives_cross_drive_relpath(monkeypatch):
    def boom(*a, **k):
        raise ValueError("path is on mount 'C:', start on mount 'D:'")
    monkeypatch.setattr(os.path, "relpath", boom)
    loaded = project.load(os.path.join(INVOICES, "invoices.rmt"))
    assert loaded.checked.ok


def test_missing_policy_warns_and_can_be_required(tmp_path):
    work = tmp_path / "inv"
    shutil.copytree(INVOICES, work)
    for name in os.listdir(work):
        if name == "policy.toml":
            (work / name).replace(tmp_path / "policy.toml.bak")
    r = _run(["check", "invoices.rmt"], work)
    assert r.returncode == 0
    assert "warning: no policy.toml" in r.stderr
    r = _run(["check", "invoices.rmt", "--require-policy"], work)
    assert r.returncode == 1
    assert "error: no policy.toml" in r.stderr
    r = _run(["check", "invoices.rmt", "--policy", str(tmp_path / "nope.toml")], work)
    assert r.returncode == 2
    assert "policy file not found" in r.stderr
