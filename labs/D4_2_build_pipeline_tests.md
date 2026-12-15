---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.2.0"
lab: "4.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D4_2_build_pipeline_tests.html"
---

# Lab 4.2 · A pipeline that stops a vulnerable change

Build a pipeline with tests, type checks, a security scan and a dependency audit.

Day 4 · Session 2: Continuous integration as the gate

### Goal

The booking service has no pipeline. Building on the pipelines of FN-102, build one that installs exactly the lock file and runs the linter, the type checks, the tests, a security scan and a dependency audit on every change, and show it failing on a vulnerable change and passing after the fix.

## What you need

- The workspace; the lab starts from `start/4.2`, with two more branches: `seeded/4.2`, an agent's change with a vulnerability, and `fix/4.2`, its fix
- The local runner `../ci_local.py`: it reads your workflow file and runs its `run:` steps on your machine, in order, stopping at the first failure. No account on a hosting service is needed
- A network connection for the dependency audit
- AI policy: full. An agent may draft the workflow; you read every line of it

### Write the workflow file 10 min

```bash
# file: terminal
uv run ../lab.py start 4.2
cat AGENTS.md
```

The commands a pipeline runs are the ones the context file names. Create `.github/workflows/ci.yml`: it runs on every pull request and on pushes to main, has read-only permissions, a time limit, and one job whose steps install with the lock file and then run the linter, the type checker, the tests, the scan and the audit.

```yaml
# file: .github/workflows/ci.yml
name: ci

on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  checks:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v6
      - uses: astral-sh/setup-uv@v7
      - name: Install
        run: uv sync --locked
      - name: Lint
        run: uv run ruff check .
      # your steps: the type check, the tests, the scan, the audit
```

`uv sync --locked` installs exactly the versions in `uv.lock` and fails when the lock no longer matches `pyproject.toml`, so the pipeline tests what you ship. Give every step a name: the name is what a developer reads when the pipeline fails.

### Rehearse its steps on your machine; commit 4 min

```bash
# file: terminal
uv run ../ci_local.py
git add .github
git commit -m "Add the CI pipeline"
```

Every step should print `ok` and the last line should say that the pipeline passed. If a step fails here, the command in your file is wrong: fix the file, not the code.

### Merge the seeded change; watch the pipeline fail 5 min

```bash
# file: terminal
git merge --no-edit seeded/4.2
uv run ../ci_local.py
```

Which step failed, and which steps before it passed? Which steps did not run at all? Read the output of the failing step: you have met this change before.

### Merge the fix; watch it pass 4 min

```bash
# file: terminal
git merge --no-edit fix/4.2
uv run ../ci_local.py
```

### Check 2 min

```bash
# file: terminal
uv run ../lab.py check 4.2
```

The check reads your workflow file and the record of your pipeline runs, `.ci/runs.jsonl`.

### ✱ Stretch

Go back to the failing state (`git switch --detach HEAD~1`) and reorder the steps so that the pipeline fails in the shortest time on the seeded change. The runner prints the seconds of each step. Then decide: is the fastest order for this change the best order for every change? Return with `git switch work/4.2`.

## Check yourself

1. The tests passed on the seeded change. What would have happened to it in a pipeline with tests only?
2. Why does the install step use the lock file and refuse to change it?
3. What must be set outside the workflow file before this pipeline is a gate and not a report?
