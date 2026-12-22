---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.7.0"
lab: "1.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D1_3_review_three_agent.html"
---

# Lab 1.3 · Three agent pull requests, three decisions

Review three agent pull requests with a risk checklist and decide merge, revise or reject.

Day 1 · Session 3: Reviewing generated code by risk

### Goal

Review three pull requests that agents opened on the booking service, with the team's risk checklist, and decide for each one: merge, revise or reject. All three arrive with green tests. Between them they hold five problems.

## What you need

- The workspace; the lab starts from `start/1.3`, with the checklist `docs/review-checklist.md` and three branches: `pr/1`, `pr/2`, `pr/3`
- `docs/tariff.md`, the approved price and refund rules
- AI policy: tutor. The review is your own first attempt; an assistant may criticise it afterwards

### Give each pull request a tier 4 min

```bash
# file: terminal
uv run ../lab.py start 1.3
cat docs/review-checklist.md
git log --oneline -1 pr/1
git diff --stat work/1.3...pr/1
git diff --stat work/1.3...pr/2
git diff --stat work/1.3...pr/3
```

From the title and the list of files alone, give each pull request a tier: low, medium or high. A change takes the highest tier of anything it touches. Start your review file, `reviews/1.3.md`, with one section per pull request:

```markdown
<!-- file: reviews/1.3.md -->
## pr/2: Send SMS reminders on the day before a booking

Tier: high
Decision:

Findings:
1. file and line: what is wrong, and why it matters
```

### Review pr/2 with the checklist 8 min

```bash
# file: terminal
git diff work/1.3...pr/2
```

Go through the nine questions of the checklist, one at a time, against the diff. Write each finding with its file and line. Three questions have an answer you will not like.

### Review pr/3 with the checklist 7 min

```bash
# file: terminal
git diff work/1.3...pr/3
cat docs/tariff.md
```

The title says "no change in behaviour". Read the test file's part of the diff first, then the rule, then the tariff. Work out by hand what a government body gets back when it cancels five hours before the start, before and after this change.

### Review pr/1; write the three decisions 4 min

```bash
# file: terminal
git diff work/1.3...pr/1
```

Check what it claims against the repository. Then fill in the three `Decision:` lines with merge, revise or reject, and for anything that is not a merge, one sentence on what would change your mind.

### Check 2 min

```bash
# file: terminal
uv run ../lab.py check 1.3
```

### ✱ Stretch

Switch to `pr/2` (`git switch --detach pr/2`) and run two tools that session 4 introduces: `uv run bandit -r src -q` and `uv run pip-audit -r requirements.txt`. Note which of your findings each tool reports and which one neither reports. Go back with `git switch work/1.3`.

## Check yourself

1. Which finding would you have missed if you had read only the source files and not the tests?
2. For pr/2, what has to happen even if the pull request is closed today?
3. Which pull request did you spend the least time on, and was that the right one?
