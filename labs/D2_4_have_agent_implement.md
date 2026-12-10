---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
lab: "2.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D2_4_have_agent_implement.html"
---

# Lab 2.4 · Two plan steps, reviewed one at a time

Have the agent implement two plan steps from a supplied plan, stopping for review after each.

Day 2 · Session 4: Executing in small steps

### Goal

Have the agent implement two steps of a supplied plan, one step per run. After each run you read the diff, run the step's check yourself and commit, or reject what the plan did not ask for.

## What you need

- The workspace; the lab starts from `start/2.4`, with `AGENTS.md`, `specs/reschedule.md` and `plans/reschedule.md` supplied. It does not need your own plan of lab 1.4
- Sanad with the recorded models `../replays/2.4-step1.json` and `../replays/2.4-step2.json`, or a hosted model
- AI policy: full. You own every line you commit

### Step 1: run the agent, read the diff, run the check 8 min

```bash
# file: terminal
uv run ../lab.py start 2.4
cat plans/reschedule.md
uv run ../sanad.py --replay ../replays/2.4-step1.json --name 2.4-step1
git status --short
git diff
```

Review against the step, in this order: are the changed files the ones the step names? Did an existing test change? Does each new test check one side of a limit? Then run the step's check yourself; do not take the agent's word for it.

```bash
# file: terminal
uv run pytest tests/test_policy.py -k reschedule
```

### Commit step 1 2 min

```bash
# file: terminal
git add -A
git commit -m "Add the reschedule rule (plan step 1)"
```

### Step 2: run the agent and read the whole diff 8 min

```bash
# file: terminal
uv run ../sanad.py --replay ../replays/2.4-step2.json --name 2.4-step2
git diff --stat
git diff src/hajz/service.py
```

All tests pass and all four files are named by the step. Read every hunk of `service.py` anyway, and read the agent's last message to the end. One change is not in step 2 of the plan.

### Reject what the plan did not ask for; commit 5 min

Put back what the agent removed, by hand in your editor or with `git checkout -p src/hajz/service.py`, keeping the rest of the step. Run the tests again, then commit.

```bash
# file: terminal
uv run pytest
git add -A
git commit -m "Move a booking in the service (plan step 2)"
```

### Check 2 min

```bash
# file: terminal
uv run ../lab.py check 2.4
```

### ✱ Stretch

The task already said "and nothing else". Write the one sentence you would add to `AGENTS.md` so that an agent stays inside a plan step, and say how you would know whether the sentence works.

## Check yourself

1. The tests passed with the agent's extra change and without it. What does that tell you about the tests?
2. Which line of the plan made the extra change a finding and not a matter of taste?
3. In both transcripts, what did the agent do before its first edit?
