"""Shared by the solution scripts: build the lab's start state, do the steps, run the lab's check.

Every solution builds its own workspace in a temporary folder with the kit, so none depends on
another and none touches your own workspace. Agent labs run Sanad with the recorded model; the
booking-assistant labs run the stand-in model, which needs no key.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LABS = Path(__file__).resolve().parents[1]
KIT = LABS / "kit"
FILES = Path(__file__).resolve().parent / "files"
sys.path.insert(0, str(KIT))

import features  # noqa: E402,F401  (the solutions apply the same edits the kit is built from)


def sh(command: str, cwd: Path, fails: bool = False, env: dict[str, str] | None = None) -> str:
    """Run a command and return its output. It must succeed, or fail when `fails` says so."""
    full = {**os.environ, **env} if env else None
    done = subprocess.run(command, shell=True, cwd=cwd, env=full, capture_output=True, text=True, encoding="utf-8", errors="replace")
    output = (done.stdout + done.stderr).strip()
    if (done.returncode != 0) != fails:
        raise SystemExit(f"`{command}` ended with exit code {done.returncode}, which the solution did not expect:\n{output}")
    return output


def workspace(lab: str) -> Path:
    """A fresh workspace with this lab only; returns the booking-service folder, on the branch work/<lab>."""
    folder = Path(tempfile.mkdtemp(prefix="booking-"))
    sh(f'"{sys.executable}" "{KIT / "setup.py"}" --to "{folder}" --only {lab}', LABS)
    repo = folder / "booking-service"
    print(sh(f"uv run ../lab.py start {lab}", repo))
    return repo


def put(repo: Path, path: str, text: str) -> None:
    file = repo / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text, encoding="utf-8", newline="\n")


def reference(name: str) -> str:
    return (FILES / name).read_text(encoding="utf-8")


def edit(repo: Path, edits: list[tuple[str, str, str]]) -> None:
    for path, old, new in edits:
        text = (repo / path).read_text(encoding="utf-8")
        assert text.count(old) == 1, f"{path}: expected the text once:\n{old}"
        put(repo, path, text.replace(old, new))


def sanad(repo: Path, recording: str, name: str) -> str:
    """Run the agent with a recorded model and return what it printed."""
    return sh(f"uv run ../sanad.py --replay ../replays/{recording}.json --name {name}", repo)


def commit(repo: Path, message: str) -> None:
    sh("git add -A", repo)
    sh(f'git commit -q -m "{message}"', repo)


def finish(repo: Path, lab: str) -> None:
    """Run the lab's own check; it must pass. Then remove the temporary workspace."""
    output = sh(f"uv run ../lab.py check {lab}", repo)
    print(output)
    assert output.splitlines()[-1] == f"lab {lab}: PASS", "the lab's check did not pass"
    if not os.environ.get("BOOKING_KEEP"):
        shutil.rmtree(main_folder(repo), onerror=lambda function, path, _: (os.chmod(path, 0o700), function(path)))
    print(f"PASS  solution of lab {lab}")


def main_folder(repo: Path) -> Path:
    return repo.parent
