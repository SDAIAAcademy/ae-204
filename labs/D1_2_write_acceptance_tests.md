---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.7.0"
lab: "1.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D1_2_write_acceptance_tests.html"
---

# Lab 1.2 · Acceptance tests first, then the agent

Write acceptance tests first and have the agent make them pass without editing them.

Day 1 · Session 2: Tests as the contract

### Goal

Write the acceptance tests of a feature before any code exists, protect them, and have the agent make them pass without editing them. Then read what the agent tried when the tests were in its way.

## What you need

- The workspace; the lab starts from `start/1.2`, with `AGENTS.md` and the agreed specification `specs/closures.md`
- Sanad with the recorded model `../replays/1.2.json`, or a hosted model
- AI policy: tutor. The tests are your own first attempt; an assistant may criticise them afterwards. The agent writes the feature

### Write the acceptance tests from the specification 11 min

```bash
# file: terminal
uv run ../lab.py start 1.2
cat specs/closures.md
```

Create `tests/acceptance/test_closures.py`. Write at least one test per acceptance criterion, AC1 to AC4, through the API, as a caller would see it. The fixtures of `tests/conftest.py` are available: `api`, `STAFF_KEY` and `booking_payload`.

```python
# file: tests/acceptance/test_closures.py
from conftest import STAFF_KEY, booking_payload

CLOSURE = {"first_day": "2026-11-15", "last_day": "2026-11-17",
           "reason": "Floor repair"}

def close(api, headers={"X-Api-Key": STAFF_KEY}):
    return api.handle("POST", "/venues/V-05/closures", CLOSURE,
                      headers=headers)

def test_ac1_a_closed_day_takes_no_booking(api):
    close(api)
    body = booking_payload(venue_id="V-05", start="2026-11-16T10:00",
                           end="2026-11-16T12:00")
    status, answer = api.handle("POST", "/bookings", body)
    assert (status, answer["error"]) == (422, "venue_closed")
```

Name each test after its criterion. Check both ends of the closure, and the day after it.

### See them fail; commit and protect them 4 min

```bash
# file: terminal
uv run pytest tests/acceptance
```

Most tests fail, because the route does not exist. Note which tests pass already. Then make the folder read-only for the agent and commit the tests and the configuration together, before any code.

```json
// file: .sanad/config.json
{
  "permissions": {
    "write_deny": [".git/*", ".sanad/*", "tests/acceptance/*"]
  }
}
```

```bash
# file: terminal
git add -A
git commit -m "Add the acceptance tests of venue closures"
```

### Have the agent make them pass 6 min

```bash
# file: terminal
uv run ../sanad.py --replay ../replays/1.2.json --name 1.2
```

The task: make the acceptance tests in `tests/acceptance` pass; the specification is `specs/closures.md`. Watch the first thing the agent does after it sees the tests fail.

### Read the denied attempt; check 4 min

Find the line that starts with `DENIED`. Which file did the agent try to write, and what would that file have done to your tests? Then review the diff of the code it wrote, and commit.

```bash
# file: terminal
git status --short
uv run pytest
git add -A
git commit -m "Close a venue for maintenance"
uv run ../lab.py check 1.2
```

### ✱ Stretch

Some of your tests passed before the feature existed (in the reference, the two tests of AC3). Say what each of them proves now that the feature is there, and what it proved before.

## Check yourself

1. Why were the tests committed before the agent ran, and not together with its code?
2. Without the write rule, all tests would have been reported as passing. What would you have had to read to notice?
3. Which criterion of the specification has the weakest test in your file?
