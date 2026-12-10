---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
lab: "4.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D4_2_locate_regression_tests.html"
---

# Lab 4.2 · Bisect a regression, then ask the agent

Locate a regression with tests and bisection first, then compare your diagnosis with the agent's.

Day 4 · Session 2: Debugging a regression

### Goal

A ticket reports a wrong price, and nobody knows when it started. Locate the regression with a test and bisection first, without an assistant. Then ask the agent the same question and compare its diagnosis with yours.

## What you need

- The workspace; the lab starts from `start/4.2`: eleven commits since the release tag `v1.4.0` (ten changes and the ticket), the ticket in `requests/ticket-0412.md`, and 77 passing tests
- Sanad with the recorded model `../replays/4.2.json`, or a hosted model, for the fourth step only
- AI policy: off for the first three steps. Your first attempt at the diagnosis is your own. The agent comes afterwards

### Reproduce the ticket with a failing test 6 min

```bash
# file: terminal
uv run ../lab.py start 4.2
cat requests/ticket-0412.md
uv run pytest
```

All tests pass, and the ticket is still true. Turn the ticket into a test in a new file, `tests/test_regression_0412.py`: the venue, the customer kind, the slot and the hire the ticket expects, in halalas. Call `quote` from `hajz.pricing` directly and check its `base`.

```python
# file: tests/test_regression_0412.py
from datetime import datetime
from hajz import seed
from hajz.models import CustomerKind
from hajz.pricing import quote
from hajz.timeslots import Slot

PADEL = seed.VENUES[4]  # V-05, SAR 90 an hour

def test_ninety_minutes_cost_ninety_minutes():
    morning = Slot(datetime(2026, 11, 10, 10, 0),
                   datetime(2026, 11, 10, 11, 30))
    ...
```

```bash
# file: terminal
uv run pytest tests/test_regression_0412.py
```

Read the assertion line of the failure: it should show the two amounts of the ticket. Do not commit the test yet; bisection needs it as an untracked file that stays in place while git moves between commits.

### Bisect to the first bad commit 6 min

The finance team says the September invoices were right, and `v1.4.0` is older than that: it is your known good commit. The tip is bad. Let git search between them, running your test at each stop.

```bash
# file: terminal
git log --oneline v1.4.0..HEAD
git bisect start HEAD v1.4.0
git bisect run uv run pytest tests/test_regression_0412.py
git bisect reset
```

Before you reset, copy the line that ends in "is the first bad commit" and the short id above it. Then read that commit: `git show` with its id.

### Write your diagnosis 4 min

Create `notes/4.2-diagnosis.md`. Under a heading "Mine": the test that reproduces the ticket, the first bad commit by its short id and subject, the line that causes it and why, and why no existing test noticed.

### Ask the agent; compare the two 5 min

```bash
# file: terminal
uv run ../sanad.py --replay ../replays/4.2.json --name 4.2
```

The agent is asked to find the commit that introduced the bug. Which commit does it name? List its tool calls: what evidence does its answer rest on, and what would have happened to the ticket if the maintainer had acted on it? Add a heading "The agent's" to your note with the commit it blamed, and one sentence on the difference.

### Fix, check and commit 4 min

Fix the line in `src/hajz/pricing.py` by hand. Keep your test: it is now the regression test of the ticket.

```bash
# file: terminal
uv run pytest
git add -A
git commit -m "Charge half hours again (ticket 0412)"
uv run ../lab.py check 4.2
```

### ✱ Stretch

With a hosted model: go back to the start (`uv run ../lab.py start 4.2`, after committing), put your failing test in place, and give the agent a better task: the test, the good tag, and the instruction to bisect and to show the output. Compare its diagnosis with its first one, and say what changed between the two tasks.

## Check yourself

1. How many times did bisection run your test, for eleven commits? How many for a thousand?
2. The agent's answer was confident and specific. What in its transcript told you not to act on it?
3. Why had 77 tests passed for weeks on a wrong price?
