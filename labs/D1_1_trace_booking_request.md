---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.8.0"
lab: "1.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D1_1_trace_booking_request.html"
---

# Lab 1.1 · Trace a booking request to a failing test

Trace a booking request through the code and find the cause of a failing test without assistance.

Day 1 · Session 1: Reading code by hand (assessed AI-off checkpoint)

### Goal

Trace one booking request through the booking service by hand, find why a test fails, and fix the cause. This is the assessed checkpoint of Day 1: you work alone, with no assistant of any kind.

## What you need

- The workspace (`booking-labs/booking-service`). If you do not have it: `uv run labs/kit/setup.py` from the course folder
- An editor and a terminal. **AI off:** no coding agent, no chat assistant, no completion in the editor
- Paper helps: draw the path

### Run the failing test and read what it reports 3 min

```bash
# file: terminal
uv run ../lab.py start 1.1
uv run pytest
cat requests/ticket-0398.md
```

One test fails, `test_back_to_back_booking_is_accepted`. Read the assertion line: which status came back, and which was expected? Do not open any source file yet.

### Trace POST /bookings and write the trace 10 min

Start at `Api.handle` in `src/booking/api.py` and follow the request of the failing test, call by call, until the place where the answer is decided. `docs/architecture.md` has the map. Write `notes/1.1-trace.md`: one numbered line per hop, with the file, the function and what it does with this request.

```markdown
<!-- file: notes/1.1-trace.md -->
1. api.py, Api.handle: matches the route POST /bookings, calls create_booking
2. api.py, create_booking: ...
```

### Predict the faulty comparison, then confirm it 5 min

At the last hop, write down the values the function receives for this request and predict what it returns, on paper, before running anything. Then confirm in one line:

```bash
# file: terminal
uv run python -c "import sys; sys.path.insert(0, 'src'); from datetime import datetime as d; from booking.timeslots import Slot, overlaps; print(overlaps(Slot(d(2026,11,2,12), d(2026,11,2,13)), Slot(d(2026,11,2,9), d(2026,11,2,12))))"
```

Add the cause to your trace: the function, the line, and the sentence of the module's own documentation it contradicts.

### Fix the cause and guard it with a unit test 5 min

Fix the code, not the test: `tests/test_api.py` stays as it is. Then add one unit test next to the cause, in `tests/test_timeslots.py`, for the case the existing tests never tried.

### Check and commit 2 min

```bash
# file: terminal
uv run pytest
uv run ../lab.py check 1.1
git add -A
git commit -m "Fix back-to-back bookings"
```

### ✱ Stretch

Find the commit that introduced the cause with `git log -p -- src/booking/timeslots.py`. It changed three lines. Which two are harmless, and how do you know?

## Check yourself

1. Which module decided the answer 409, and which module only reported it?
2. Why did the 77 other tests pass with the defect in place?
3. What does "half-open" mean for two bookings that touch?
