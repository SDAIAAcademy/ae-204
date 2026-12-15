---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.2.0"
lab: "2.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D2_3_one_deadline_down.html"
---

# Lab 2.3 · One deadline down the chain

Measure abandoned requests and orphan drafts when every hop keeps its own fixed timeout, then pass the caller's deadline down the chain and measure again.

Day 2 · Session 3: Deadlines, timeouts and cancellation

### Goal

The portal waits 800 milliseconds for the booking assistant, which waits up to 5 seconds for the model. Measure the requests the portal abandons and the drafts written after it has gone. Then read the caller's deadline from its header, derive each timeout from the time left, pass the deadline to the model, and write nothing once the caller has gone. Measure again.

## What you need

- The workspace; the lab starts from `start/2.3`: the booking service with the booking assistant (`src/booking/assist/`, described in `docs/assist.md`), its stand-in model and `tools/measure.py`
- `deadline.py`, complete: `Deadline.from_header`, `left()` in seconds (infinite without a header), `header()` and `DeadlineExceeded`. The stand-in honours `X-Deadline-Ms`: it stops at that budget and answers 504
- AI policy: full. Use Sanad or your own coding agent if you like; read every line it writes before you measure, and be ready to explain where each millisecond goes

### Run the chain with slow model calls 4 min

```bash
# file: terminal
uv run ../lab.py start 2.3
uv run python tools/measure.py 2.3
```

The measurement takes a few seconds. The portal sends 24 requests, four at a time, each with `X-Deadline-Ms: 800`, and gives up after 800 ms. The stand-in answers in 150 ms, and every fourth call takes 1,500 ms more. Read the table: what the callers got, the drafts written that no caller received, and the model time spent after the callers had gone.

### Find the hop that outlives its caller 4 min

Open `BookingAssistant.route` in `service.py` and follow the POST to the model call in `Extractor.run`. Which timeout does the model call get, where does it come from, and what happens to the portal's header? Then follow the answer of a slow call: what does `Extractor.run` do with it after the portal has given up?

### Read the deadline header and derive the timeout 8 min

In the POST route of `service.py`:

- Build a `Deadline` from the `x-deadline-ms` header (the handler has lower-cased the names)
- Keep a margin of 100 ms to write and answer: the model call's budget is the smaller of the configured timeout and the time left minus the margin
- When the budget is under 200 ms, the shortest call worth starting, answer 504 at once without calling the model
- Pass the budget to `Extractor.run` as its timeout, and to the model as `X-Deadline-Ms` in milliseconds
- Catch `ModelTimeout` and answer 504 with an error code and a sentence, not a 500

Name the two numbers as constants at the top of the module.

### Skip the call and the write when time has run out 5 min

Give `Extractor.run` a `deadline` parameter, and pass it from the route. After the model answers and before `save_draft`, check the time left once more: under 50 ms, raise `DeadlineExceeded` and write nothing. Answer 504 for it in the route, like a timeout. Without a header, `left()` is infinite and nothing changes for callers that send none.

### Measure again, check and commit 4 min

```bash
# file: terminal
uv run python tools/measure.py 2.3
uv run pytest
git add -A
git commit -m "Booking assistant: one deadline down the chain, no write after the caller has gone"
uv run ../lab.py check 2.3
```

The check wants at least one 504 among the answers, at most one orphan draft, at most 300 ms of model time after the callers gave up, at least one model call stopped at its deadline, and every test green.

### ✱ Stretch

Give the model call a share of the time left instead of all of it, for example 60%, and measure what changes. Which numbers in the table move, and which do not? What could the booking assistant do with the time it kept back?

## Check yourself

1. The portal sends 900 ms, and your checks take 120 ms before the model call. Which timeout does the model call get, and what does the header to the model say?
2. Why does the header carry a duration and not a clock time?
3. Six requests still fail. What is better for the resident now than before?
