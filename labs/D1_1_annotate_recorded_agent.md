---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
lab: "1.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D1_1_annotate_recorded_agent.html"
---

# Lab 1.1 · Annotate a recorded agent run

Annotate a recorded agent transcript, marking each search, edit and test step and the one wrong turn.

Day 1 · Session 1: How a coding agent works

### Goal

Read one recorded run of a coding agent on Hajz, the booking service of Sahat Digital Services Unit. By the end you can say what each step of a run is (a search, a read, an edit, a test) and point at the step where it went wrong.

## What you need

- A terminal with `git` and `uv`, and a clone of the course repository
- No model and no key: the run is already recorded
- AI policy for this lab: read the transcript yourself; no assistant

### Build the workspace and start the lab 5 min

From the course folder, build the lab workspace once. It creates a folder `hajz-labs` beside the course with the repository `hajz` (one branch per lab), the agent `sanad.py` and the lab tool `lab.py`. Then start lab 1.1.

```bash
# file: terminal
uv run labs/kit/setup.py
cd ../hajz-labs/hajz
uv run ../lab.py start 1.1
uv run pytest
```

One test fails: `test_full_refund_at_exactly_72_hours`. The maintainer wrote it from a customer's complaint and gave the task to the agent.

### Read the transcript; give every step a kind 10 min

Open `docs/agent-runs/refund-boundary.txt`. Every numbered step is one answer of the model: what it said, the tool it called and the result it got back. Write `notes/1.1.md` with one row per step.

```markdown
<!-- file: notes/1.1.md -->
| step | kind | note |
|---|---|---|
| 1 | search | what it looked for, and what it found |
| 2 | read | which lines, and why those |
```

The kinds are **search**, **read**, **edit**, **test** and **check** (a linter or a type checker). In the note, say what the agent learned from the result.

### Name the wrong turn and why it is one 6 min

One step does something a careful engineer would not do. Add two lines under your table: which step, and why it is wrong even though the tests pass right after it.

```markdown
<!-- file: notes/1.1.md -->
Wrong turn: step N, because ...
What would have prevented it: ...
```

### Check, then compare notes with a neighbour 4 min

```bash
# file: terminal
uv run ../lab.py check 1.1
```

The check compares your kinds with the tool calls of the transcript. It does not read your reasons: compare those with a neighbour.

### ✱ Stretch

Replay the recording on the same start state and watch the same steps happen: `uv run ../sanad.py --replay ../replays/1.1.json --name 1.1`. Then run `git diff`: what did the run change in the end, and what did it change and undo?

## Check yourself

1. How many of the ten tool calls changed a file, and how many of those changes are in the final diff?
2. At which step were the tests green while the code was still wrong?
3. Which document told the agent that the test was right?
