# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Run the steps of a GitHub Actions workflow file on this machine, in order.

    uv run ../ci_local.py                          # .github/workflows/ci.yml
    uv run ../ci_local.py path/to/workflow.yml

It reads the jobs of the file and runs every `run:` line in the repository, stopping a job at
its first failing step, as the hosted runner does. Steps that call an action (`uses:`) are
shown and skipped: they prepare the hosted runner, and your machine is prepared already. This
is a rehearsal, not the runner: it does not start a clean machine, and it ignores `if:`,
matrices and services. Every run is added to .ci/runs.jsonl, the evidence of the lab.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

import yaml


def main() -> int:
    file = Path(sys.argv[1] if len(sys.argv) > 1 else ".github/workflows/ci.yml")
    if not file.exists():
        print(f"no workflow file at {file.as_posix()}")
        return 2
    workflow = yaml.safe_load(file.read_text(encoding="utf-8")) or {}
    triggers = workflow.get("on", workflow.get(True))  # YAML reads a bare `on` as true
    print(f"workflow: {workflow.get('name', file.name)}   triggers: {triggers}")
    steps_done: list[dict] = []
    passed = True
    for job_name, job in (workflow.get("jobs") or {}).items():
        print(f"\njob {job_name}")
        for number, step in enumerate(job.get("steps") or [], start=1):
            name = step.get("name") or step.get("uses") or f"step {number}"
            if "uses" in step:
                print(f"  -    {name}  (an action: skipped here)")
                continue
            exit_code = 0
            began = time.monotonic()
            for command in [line.strip() for line in str(step.get("run", "")).splitlines() if line.strip()]:
                done = subprocess.run(command, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
                exit_code = done.returncode
                steps_done.append({"job": job_name, "step": name, "command": command, "exit": exit_code})
                if exit_code != 0:
                    tail = (done.stdout + done.stderr).strip().splitlines()[-12:]
                    print(f"  FAIL {name}: {command}  ({time.monotonic() - began:.1f} s)")
                    print("\n".join("         " + line for line in tail))
                    break
            if exit_code != 0:
                passed = False
                print("       the job stops here: later steps do not run")
                break
            print(f"  ok   {name}  ({time.monotonic() - began:.1f} s)")
    log = Path(".ci/runs.jsonl")
    log.parent.mkdir(exist_ok=True)
    head = subprocess.run("git rev-parse --short HEAD", shell=True, capture_output=True, text=True).stdout.strip()
    with log.open("a", encoding="utf-8") as out:
        out.write(json.dumps({"head": head, "workflow": file.as_posix(), "passed": passed, "steps": steps_done}) + "\n")
    print(f"\npipeline {'passed' if passed else 'FAILED'} at {head}   (recorded in {log.as_posix()})")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
