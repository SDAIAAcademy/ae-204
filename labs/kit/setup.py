"""Build the lab workspace: the booking-service repository with one branch per lab, and the lab tools.

    uv run labs/kit/setup.py                 # into a folder named booking-labs beside the course
    uv run labs/kit/setup.py --to <folder>   # somewhere else
    uv run labs/kit/setup.py --only 2.1      # one lab only (quicker)

The workspace holds:

    booking-service/  the repository: main, a branch lab/<id> and a tag start/<id> per lab
    sanad.py          the coding agent        replays/     recorded models, one per agent lab
    lab.py            start a lab, check it   ci_local.py  run a workflow file's steps here

Python standard library and git only. Authors and dates are fixed, so the commit ids are the
same on every machine.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

KIT = Path(__file__).resolve().parent
sys.path.insert(0, str(KIT))

import states  # noqa: E402

FIRST_DAY = datetime(2026, 9, 1, 9, 0)


def git(repo: Path, *args: str, env: dict[str, str] | None = None) -> str:
    done = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, encoding="utf-8", env=env)
    if done.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed:\n{done.stdout}{done.stderr}")
    return done.stdout.strip()


def commit(repo: Path, author: str, message: str, when: datetime) -> None:
    stamp = when.strftime("%Y-%m-%dT%H:%M:%S+03:00")
    mail = author.lower().replace(" ", "-") + "@unit.example"
    env = dict(os.environ, GIT_AUTHOR_NAME=author, GIT_AUTHOR_EMAIL=mail, GIT_AUTHOR_DATE=stamp,
               GIT_COMMITTER_NAME=author, GIT_COMMITTER_EMAIL=mail, GIT_COMMITTER_DATE=stamp)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--no-gpg-sign", "-m", message, env=env)


def copy_tree(source: Path, target: Path) -> None:
    for file in sorted(source.rglob("*")):
        if file.is_file() and "__pycache__" not in file.parts:
            out = target / file.relative_to(source)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(file.read_bytes())


def apply(repo: Path, operation: tuple) -> None:
    kind = operation[0]
    if kind == "overlay":
        folder = KIT / "overlay" / operation[1]
        if not folder.is_dir():
            raise SystemExit(f"the kit has no overlay named {operation[1]}")
        copy_tree(folder, repo)
    elif kind == "write":
        file = repo / operation[1]
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(operation[2], encoding="utf-8", newline="\n")
    elif kind == "edits":
        apply_edits(repo, operation[1])
    else:
        raise SystemExit(f"unknown operation {kind}")


def apply_edits(repo: Path, edits: list[tuple[str, str, str]]) -> None:
    for path, old, new in edits:
        file = repo / path
        text = file.read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise SystemExit(f"{path}: the text to replace occurs {text.count(old)} times, not once:\n{old}")
        file.write_text(text.replace(old, new), encoding="utf-8", newline="\n")


def needed(only: list[str]) -> list[str]:
    """The branches to build, parents first."""
    if not only:
        return list(states.BRANCHES)
    wanted: list[str] = []
    for lab in only:
        if f"lab/{lab}" not in states.BRANCHES:
            raise SystemExit(f"no lab {lab}; the labs are {', '.join(states.LABS)}")
        wanted += [f"lab/{lab}", *states.EXTRA.get(lab, [])]
    return [name for name in states.BRANCHES if name in wanted]


def build(workspace: Path, only: list[str]) -> Path:
    repo = workspace / "booking-service"
    repo.mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    for key, value in (("core.autocrlf", "false"), ("core.longpaths", "true"), ("user.name", "Lab participant"),
                       ("user.email", "participant@unit.example"), ("commit.gpgsign", "false"), ("advice.detachedHead", "false")):
        git(repo, "config", key, value)
    copy_tree(KIT / "base", repo)
    commit(repo, states.MAINTAINER, "Booking service 1.4.0", FIRST_DAY)
    git(repo, "tag", "v1.4.0")
    for number, name in enumerate(states.BRANCHES):
        if name not in needed(only):
            continue
        parent, commits = states.BRANCHES[name]
        git(repo, "switch", "-q", "-c", name, parent)
        for step, (author, message, operations) in enumerate(commits):
            for operation in operations:
                apply(repo, operation)
            commit(repo, author, message, FIRST_DAY + timedelta(days=number + 1, hours=step))
        if name.startswith("lab/"):
            git(repo, "tag", "start/" + name.split("/")[1])
    git(repo, "switch", "-q", "main")
    return repo


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the lab workspace")
    parser.add_argument("--to", type=Path, default=KIT.parents[2] / "booking-labs", help="the workspace folder")
    parser.add_argument("--only", action="append", default=[], help="build one lab only; repeatable")
    parser.add_argument("--force", action="store_true", help="replace the booking-service folder of an existing workspace")
    args = parser.parse_args()
    workspace = args.to.resolve()
    if (workspace / "booking-service").exists():
        if not args.force:
            raise SystemExit(f"{workspace / 'booking-service'} exists. Your work is in it. Pass --force to replace it.")
        shutil.rmtree(workspace / "booking-service", onerror=lambda function, path, _: (os.chmod(path, 0o700), function(path)))
    repo = build(workspace, args.only)
    for tool in ("lab.py", "ci_local.py"):
        shutil.copyfile(KIT / tool, workspace / tool)
    shutil.copyfile(KIT.parent / "sanad.py", workspace / "sanad.py")
    copy_tree(KIT.parent / "replays", workspace / "replays")
    branches = git(repo, "branch", "--format=%(refname:short)").split()
    print(f"workspace: {workspace}")
    print(f"repository: booking-service, {len(branches)} branches, main at {git(repo, 'rev-parse', '--short', 'main')}")
    print("next: cd into booking-service, then  uv run ../lab.py start <lab>   (for example 1.1)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
