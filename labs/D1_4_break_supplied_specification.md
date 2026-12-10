---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
lab: "1.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D1_4_break_supplied_specification.html"
---

# Lab 1.4 · A plan with a check for every step

Break a supplied specification into small steps, each with a check that proves it is done.

Day 1 · Session 4: Plans an agent can follow

### Goal

Break the agreed specification for moving a booking into a plan of small steps. Each step names its files, the criteria it covers and one command that proves it is done. On Day 2 an agent follows a plan like this one.

## What you need

- The workspace (`hajz-labs/hajz`). The lab starts from a supplied specification, so it does not need your result of lab 1.3
- AI policy: write the plan yourself; the code map below is all the help you need

### Read the specification and the modules it touches 6 min

```bash
# file: terminal
uv run ../lab.py start 1.4
cat specs/reschedule.md
cat docs/architecture.md
```

For each criterion, find the module where its rule belongs. The architecture note says which module may do what: rules in `policy.py`, every change to a booking in `service.py`, SQL in `store.py`, HTTP shapes in `api.py`.

### Write the steps: change, files, criteria covered 10 min

Create `plans/reschedule.md`. Order the steps so that each one can be tested without the ones after it: the innermost rule first, the route last.

```markdown
<!-- file: plans/reschedule.md -->
## Step 1: the rule
- Change: what exists after this step that did not exist before
- Files: src/hajz/policy.py, tests/test_policy.py
- Covers: AC3, AC4
- Check: `uv run pytest tests/test_policy.py -k reschedule`
```

A step that needs more than four files is two steps. Every criterion, AC1 to AC5, is covered by at least one step.

### Give each step one command as its check 6 min

The check is a command that fails before the step and passes after it. "Review the code" is not a check. Use `-k` to select the tests of the step by name, and make the last step run every gate: tests, linter, type checker.

### Check and commit 3 min

```bash
# file: terminal
uv run ../lab.py check 1.4
git add -A
git commit -m "Plan moving a booking"
```

### ✱ Stretch

Mark each step with the autonomy you would allow an agent: **suggest** (it proposes a diff, you apply it) or **step** (it edits and runs the check, you review the diff). Which step touches money, and does that change your answer?

## Check yourself

1. If step 2 fails its check, do you know which files to look at without reading step 3?
2. Which check would still pass if the agent implemented nothing?
3. Where is the count of earlier moves stored, and which step decides that?
