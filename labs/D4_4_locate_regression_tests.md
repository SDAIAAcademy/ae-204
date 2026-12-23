---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.8.0"
lab: "4.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D4_4_locate_regression_tests.html"
---

# Lab 4.4 · Roll back, then bisect the regression

Decide between rollback and fix-forward for a pricing regression, reproduce it with a failing test, find the first bad commit by bisection, and compare your diagnosis with the agent's.

Day 4 · Session 4: A regression in production: roll back, then debug

### Goal

A ticket reports a wrong price in production, and nobody knows when it started. First decide how to stop the harm: roll back or fix forward. Then locate the regression with a test and bisection, without an assistant. Then ask the agent the same question and compare its diagnosis with yours.

## What you need

- The workspace; the lab starts from `start/4.4`: eleven commits since the release tag `v1.4.0` (ten changes and the ticket), the ticket in `requests/ticket-0412.md`, and 77 passing tests
- Sanad with the recorded model `../replays/4.4.json`, or a hosted model, for the fourth step only
- AI policy: off for the first three steps. The decision and the first diagnosis are your own. The agent comes afterwards

### Decide: roll back or fix forward, and why 3 min

```bash
# file: terminal
uv run ../lab.py start 4.4
cat requests/ticket-0412.md
git log --oneline v1.4.0..HEAD
git diff --stat v1.4.0 HEAD
```

Customers are being charged now, and you do not know the cause yet. Create `notes/4.4-diagnosis.md` and start it with your first decision: roll back to `v1.4.0` or fix forward, and why. Base it on three facts you can read now: how much each wrong booking costs, whether the cause is known, and whether anything since the release changed the shape of the data, which would make a rollback unsafe.

### Reproduce the ticket with a failing test 5 min

```bash
# file: terminal
uv run pytest
```

All tests pass, and the ticket is still true. Turn the ticket into a test in a new file, `tests/test_regression_0412.py`: the venue, the customer kind, the slot and the hire the ticket expects, in halalas. Call `quote` from `booking.pricing` directly and check its `base`.

```python
# file: tests/test_regression_0412.py
from datetime import datetime
from booking import seed
from booking.models import CustomerKind
from booking.pricing import quote
from booking.timeslots import Slot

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
git bisect start HEAD v1.4.0
git bisect run uv run pytest tests/test_regression_0412.py
git bisect reset
```

Before you reset, copy the line that ends in "is the first bad commit" and the short id above it. Then read that commit: `git show` with its id.

### Write your diagnosis; compare it with the agent's 6 min

Under a heading "Mine" in your note: the test that reproduces the ticket, the first bad commit by its short id and subject, the line that causes it and why, and why no existing test noticed. Then ask the agent:

```bash
# file: terminal
uv run ../sanad.py --replay ../replays/4.4.json --name 4.4
```

The agent is asked to find the commit that introduced the bug. Which commit does it name, and what evidence does its answer rest on? Add a heading "The agent's" with the commit it blamed, and one sentence on the difference.

### Fix, check and commit 5 min

Now the cause is known and the fix is one line with a test: this is when fixing forward is safe. Fix the line in `src/booking/pricing.py` by hand. Keep your test: it is now the regression test of the ticket.

```bash
# file: terminal
uv run pytest
git add -A
git commit -m "Charge half hours again (ticket 0412)"
uv run ../lab.py check 4.4
```

### ✱ Stretch

With a hosted model: go back to the start (`uv run ../lab.py start 4.4`, after committing), put your failing test in place, and give the agent a better task: the test, the good tag, and the instruction to bisect and to show the output. Compare its diagnosis with its first one, and say what changed between the two tasks.

## Check yourself

1. What would have made a rollback to `v1.4.0` unsafe, and what would you have done then?
2. How many times did bisection run your test, for eleven commits? How many for a thousand?
3. The agent's answer was confident and specific. What in its transcript told you not to act on it?
