---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.3.0"
lab: "3.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D3_1_keep_every_request.html"
---

# Lab 3.1 · Keep every request through an outage

Send 30 requests, 25 of them while the model is down, and restart the worker halfway; count lost and duplicated requests with an in-memory queue, then with a durable one.

Day 3 · Session 1: Queues and asynchronous jobs

### Goal

The model goes down while booking requests keep arriving, and the worker restarts halfway. Keep every request: store each job in a table with a status, make a resent request one job, and stop retrying what can never succeed. Measure lost and duplicated requests before and after.

## What you need

- The workspace; the lab starts from `start/3.1`: the booking service with the booking assistant (`src/booking/assist/`, described in `docs/assist.md`), its stand-in model and `tools/measure.py`
- The queue module `src/booking/assist/jobs.py`: an in-memory queue in use, and a `SqliteQueue` whose table is given and whose five methods are empty
- AI policy: full. Use Sanad or your own coding agent if you like; read every line it writes before you measure, and be ready to explain it

### Run the outage with the in-memory queue 4 min

```bash
# file: terminal
uv run ../lab.py start 3.1
uv run python tools/measure.py 3.1
```

The measurement runs on a virtual clock and takes under a minute. The portal posts 5 requests to `/v1/jobs` and posts 3 of them again with the same `Idempotency-Key`, as a client does after a timeout. Then the model goes down, 25 more requests and one blank one arrive, the worker restarts, and the model comes back.

Read the table: duplicate drafts, requests answered 202, requests completed after the model came back, and lost. Then read `make_queue`, `MemoryQueue` and `Worker.run_once` in `jobs.py`. Which line explains each bad number?

### Store jobs in a table with a status 8 min

Make `make_queue(path)` return a `SqliteQueue` on that path, and write its methods against the table `TABLE` at the top of the module:

- `submit` inserts a row with status `queued` and returns a new id such as `J-0001`. Leave `idem_key` empty for now: step 3 uses it
- `due(now)` returns the queued rows whose `next_at` has come, as dictionaries
- `done` sets the status to `done` and keeps the draft id
- `failed` adds one to `attempts`, keeps the error, and moves `next_at` to `now + 2 ** attempts`: 2, 4, 8, 16 seconds
- `get` returns the row as a dictionary, or `None`

Take `self.lock` around every use of `self.db`, and commit after every write: a row that is not committed is lost at the restart like before. Measure again: nothing should be lost now.

### Add an idempotency key to each job 5 min

In `submit`, when a key is given: if a row with that `idem_key` exists, return its id and insert nothing; otherwise store the key with the new row. The column is `UNIQUE`, so the database also refuses a second row if two posts race.

```bash
# file: terminal
uv run python tools/measure.py 3.1
```

Duplicate drafts should be 0, and 5 drafts written for the 8 posts.

### Stop after five attempts in a dead-letter state 4 min

In `failed`, set the status to `dead` when the worker says the error is not retryable (it passes `retryable=False` when the model refused the request, a 4xx) or when `attempts` reaches `MAX_ATTEMPTS`. Make sure `due` never returns a dead job. One job should end dead: which one, and why can it never succeed?

### Measure again, check and commit 4 min

```bash
# file: terminal
uv run python tools/measure.py 3.1
uv run pytest
git add -A
git commit -m "Booking assistant: durable job queue with idempotency keys and a dead-letter state"
uv run ../lab.py check 3.1
```

### ✱ Stretch

Show the dead-letter jobs to the staff app: add a route to `service.py` that lists the dead jobs with their last error. Then decide who empties that queue, how often, and what they do with each job, and write it as three lines in `docs/assist.md`.

## Check yourself

1. All 26 posts during the outage got 202 in both runs. What does a 202 promise, and which run kept the promise?
2. The worker writes a draft and stops before it marks the job done. What happens after the restart, and what would make that harmless?
3. With waits of 2, 4, 8 and 16 seconds and five attempts, how long an outage does a job survive? What would you change for an outage of an hour?
