---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.6.0"
lab: "2.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D2_2_nothing_invalid_reaches.html"
---

# Lab 2.2 · Nothing invalid reaches the table

Run 120 booking requests through the extractor, count the invalid rows written today, then add validation, one repair and a review queue until none is written.

Day 2 · Session 2: Validating model output before it is written

### Goal

The extractor writes whatever the model answers. Run 120 booking requests through it and count the invalid drafts it writes today. Then check every answer against the schema before the write, repair it once with the errors, send what still fails to the review queue, and record the request id and the versions on every row. Measure until no invalid draft is written.

## What you need

- The workspace; the lab starts from `start/2.2`: the booking service with the booking assistant (`src/booking/assist/`, described in `docs/assist.md`), its stand-in model and `tools/measure.py`
- `schema.py`, whose docstring states the six keys and their rules and whose `check` accepts everything; `Extractor.run` in `extract.py`; `save_draft` and `save_review` in `store.py`
- AI policy: full. Use Sanad or your own coding agent if you like; read every rule it writes against the docstring before you measure

### Run the 120 requests and count the invalid rows 4 min

```bash
# file: terminal
uv run ../lab.py start 2.2
uv run python tools/measure.py 2.2
```

The tool sends 120 requests, in Arabic and English, through the extractor and the stand-in model, then checks every stored draft with a validator of its own. Read the table and the invalid rows printed under it. Which three kinds of mistake does the model make? How many rows carry a request id and the versions?

### Write the schema check 7 min

Write `check(draft)` in `schema.py` from its docstring: one short sentence per problem, an empty list for a draft that may be written. Anything that is not a dictionary is a problem; a missing key and an extra key are problems; `True` is not a whole number, although Python says `isinstance(True, int)`; a date must parse with `date.fromisoformat` and be written as ten characters.

Test it in a new file `tests/assist/test_schema.py`, one test per kind of problem, starting from a good draft:

```python
# file: tests/assist/test_schema.py
from booking.assist.schema import check

GOOD = {"venue_id": "V-07", "date": "2026-11-03", "start_hour": 10,
        "hours": 2, "attendees": 9, "purpose": "meeting"}

def test_a_good_draft_has_no_problems():
    assert check(GOOD) == []

def test_a_date_written_day_first_is_refused():
    ...
```

```bash
# file: terminal
uv run pytest tests/assist/test_schema.py
```

### Add one repair call that sends the errors back 6 min

In `Extractor.run`, parse the answer and check it. When there are problems, call the model once more with the same messages, the model's answer as an `assistant` message, and a `user` message that begins `Validation errors:` and lists the problems. Check the second answer the same way. One repair, never a loop: each one is a paid call inside the caller's time.

### Send what still fails to the review queue 4 min

When the repaired answer still has problems, write it with `save_review`: the request, the raw answer and the problems. Otherwise write it with `save_draft`. Pass `request_id`, `model_version` (from the reply's `model` field) and `prompt_version` to both, and return `status` `"review"` or `"draft"` so the caller can tell them apart.

### Measure again, check and commit 4 min

```bash
# file: terminal
uv run python tools/measure.py 2.2
uv run pytest
git add -A
git commit -m "Booking assistant: check model output before the write, repair once, review the rest"
uv run ../lab.py check 2.2
```

The check wants no invalid draft, at least one row in the review queue, no row without its request id and versions, at most 140 model calls, at least four tests in `tests/assist/test_schema.py`, and every test green.

### ✱ Stretch

Find the requests whose drafts are valid in shape and still wrong for the venue (there are two among the 120), and say which check would catch them. Compare each draft's `attendees` with the venue's capacity in `booking.seed`, and look for an existing function of the booking service that already refuses such a booking. Should such a draft be repaired by the model, or reviewed by a person?

## Check yourself

1. How many model calls did one repair add, in percent? What would a second repair have added, and recovered?
2. Two requests still fail after the repair. Why is a second repair not the answer, and what does the person who reviews them see?
3. A new prompt version goes live next week. Which query tells you whether it raised the review rate?
