---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.2.0"
lab: "2.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D2_4_stop_retry_storm.html"
---

# Lab 2.4 · Stop the retry storm

Measure how three layers of retries multiply the calls to a failing model, then retry at one layer with backoff, jitter and a budget, and measure again.

Day 2 · Session 4: Retries, backoff and retry budgets

### Goal

The portal, the booking assistant and the model client each try a failed call four times. Measure how these layers multiply the calls to a model that is down, rejects a request, or fails now and then. Then retry only what may pass, at one layer, with exponential backoff, jitter and a retry budget, and calculate and measure the load again.

## What you need

- The workspace; the lab starts from `start/2.4`: the booking service with the booking assistant (`src/booking/assist/`, described in `docs/assist.md`), its stand-in model and `tools/measure.py`
- `retry.py`: `call` and `RetryBudget` are complete; `Policy.delay`, `retryable`, `POLICIES` and `BUDGET_RATIO` are yours to change
- AI policy: full. Use Sanad or your own coding agent if you like; check every number it chooses against your own calculation

### Run the outage and count the model calls 4 min

```bash
# file: terminal
uv run ../lab.py start 2.4
uv run python tools/measure.py 2.4
```

The measurement uses a virtual clock, so waits cost no real time. It runs four scenarios through the three layers: an outage of the model for 20 requests, 10 requests the model rejects with 400, 200 requests while 1 model call in 10 fails, and 100 callers that fail at the same moment. Read the table.

### Calculate the multiplier by hand 3 min

Before you change anything, calculate on paper: how many model calls does one request make in the outage, with 4 attempts at each of three layers? How many for 20 requests, and for the 10 rejected ones? Compare with the table. Then calculate what the outage would send to the model at 50 requests a second.

### Retry only retryable statuses, at one layer 6 min

In `retry.py`:

- Make `retryable` say yes only to the errors that may pass next time: the client's `ModelUnavailable` (429, 500, 502, 503, a refused connection) and `ModelTimeout`. A `ModelRejected` gets the same answer every time
- Choose the one layer that retries, and give the other two a single attempt in `POLICIES`. Which layer sees the model's status and its Retry-After?

```bash
# file: terminal
uv run python tools/measure.py 2.4
```

### Add backoff with jitter and a retry budget 7 min

- Write `Policy.delay`: the wait doubles with each retry from `base_s` (100, 200, 400 ms) up to `cap_s`; with `jitter`, the wait is a random number from 0 to that value, drawn with the `rng` it is given, so the measurement can repeat it
- Turn on jitter in the retrying layer's policy
- Set `BUDGET_RATIO` so that retries stay under 10% of the requests (with at least 2 allowed). `call` already asks the budget before each retry

### Measure again, check and commit 5 min

```bash
# file: terminal
uv run python tools/measure.py 2.4
uv run pytest
git add -A
git commit -m "Booking assistant: retry in one layer, with backoff, jitter and a budget"
uv run ../lab.py check 2.4
```

The check wants exactly one layer with more than one attempt, at most 40 model calls in the outage, exactly 10 calls for the 10 rejected requests, at least 190 of 200 requests succeeding under partial failure, at most 40 retries in the busiest 10 ms, and every test green.

### ✱ Stretch

Run the partial-failure scenario with a budget of 5% and of 20%, and explain the difference in successful requests. Note the outage calls for each too. Put your committed value back afterwards: one of the two fails the check.

## Check yourself

1. The portal tries 4 times, the booking assistant 3 and the client 3, and the model is down. How many calls a second reach it at 10 requests a second?
2. Why does jitter lower the busiest moment but not the number of calls?
3. The booking assistant's POST timed out at the portal. Why may the portal not simply send it again today, and what does Day 3 add to make that safe?
