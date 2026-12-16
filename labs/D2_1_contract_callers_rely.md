---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.3.0"
lab: "2.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D2_1_contract_callers_rely.html"
---

# Lab 2.1 · A contract the callers can rely on

Make the booking assistant's endpoint pass eight contract cases: client errors as 4xx, server faults as 5xx with Retry-After, no stack traces, and version identifiers in every answer.

Day 2 · Session 1: HTTP contracts and status semantics

### Goal

The portal and the staff app branch on the status that the booking assistant answers. Today it answers 500, with a stack trace, to almost everything. Make the endpoint pass eight contract cases: client errors as 4xx, server faults as 5xx with Retry-After when waiting helps, no stack trace in any body, and a request id and the model and prompt versions in every answer.

## What you need

- The workspace; the lab starts from `start/2.1`: the booking service with the booking assistant (`src/booking/assist/`, described in `docs/assist.md`), its stand-in model and `tools/measure.py`
- The handler `BookingAssistant.handle` and `BookingAssistant.route` in `src/booking/assist/service.py`, and the model client's three errors in `client.py`: `ModelUnavailable`, `ModelTimeout`, `ModelRejected`
- AI policy: full. Use Sanad or your own coding agent if you like; read every hunk against the case it fixes before you measure, and be ready to explain each status

### Start the lab and run the contract cases 4 min

```bash
# file: terminal
uv run ../lab.py start 2.1
uv run python tools/measure.py 2.1
```

The tool starts the stand-in model, builds the booking assistant, and sends eight requests: a valid one, one with the caller's `X-Request-Id`, a body that is not JSON, a body with no text, a text of 2,500 characters, a draft id that does not exist, one while the model is down, and one while it is slower than the booking assistant's timeout. It prints the status each case wants, the status it got, and why it fails.

### Read each failure: status, body and headers 4 min

For each failing case, decide two things before you touch the code: whose fault it is, the caller's or ours, and whether waiting can help. That pair gives the status. Then open `service.py` and find the line that turns every exception into the same answer. What does the body of that answer contain, and who can read it?

### Map each error to its status in the handler 8 min

In `service.py`:

- Check the request before the model call. A body that is not a JSON object is 400; a missing or empty `text`, or one longer than `MAX_TEXT`, is 422. A small exception class of your own with a status, a code and a message keeps this in one place
- An unknown draft is 404, not an `assert`
- In `handle`, map the model client's errors: `ModelUnavailable` to 503 with `Retry-After` taken from the error's `retry_after`, `ModelTimeout` to 504, `ModelRejected` to 502
- Anything else is 500. Log the exception; put only an error code, a sentence and the request id in the body

Write the tests as you go, in a new file `tests/assist/test_service.py`, with a fake model object that answers or raises the error you give it, so they run without the stand-in:

```python
# file: tests/assist/test_service.py
import json
from types import SimpleNamespace

from booking.assist.client import ModelTimeout, ModelUnavailable
from booking.assist.extract import Extractor
from booking.assist.jobs import MemoryQueue
from booking.assist.service import BookingAssistant
from booking.assist.store import AssistStore

GOOD = {"venue_id": "V-07", "date": "2026-11-03", "start_hour": 10,
        "hours": 2, "attendees": 9, "purpose": "meeting"}

class Model:
    def __init__(self, error=None):
        self.model, self.error = "m-2026-09", error

    def chat(self, messages, **_):
        if self.error:
            raise self.error
        return {"model": self.model,
                "choices": [{"message": {"content": json.dumps(GOOD)}}]}

def assist(error=None):
    store = AssistStore()
    return BookingAssistant(Extractor(Model(error), store), MemoryQueue(),
                  lambda: SimpleNamespace(timeout_s=1.0), store)

def test_a_body_that_is_not_json_is_the_callers_error():
    status, _, body = assist().handle(
        "POST", "/v1/booking-requests", b'{"text": ', {})
    ...
```

### Add the request id and the version fields 5 min

In `handle`, take the caller's `X-Request-Id`, or make one such as `req-5f2c91a04be3`. Put it in every answer, in the body and in the `X-Request-Id` header, the errors included, and send it on to the model. Then make `Extractor.run` in `extract.py` return `model_version`, taken from the model's reply, and `prompt_version`, which is `PROMPT_VERSION`.

### Run the cases again, check and commit 4 min

```bash
# file: terminal
uv run python tools/measure.py 2.1
uv run pytest
git add -A
git commit -m "Booking assistant: statuses callers can act on, request ids and versions"
uv run ../lab.py check 2.1
```

The check wants all eight cases passing, at least four tests in `tests/assist/test_service.py`, and every test green.

### ✱ Stretch

Add the case of a model that answers 429: a test whose fake model raises `ModelUnavailable("limited", 429, 1)`, or by hand with `uv run python tools/assist.py standin rate_per_s=1` and `uv run python tools/assist.py serve` in a second terminal. Decide what the booking assistant answers its own caller, 429 or 503, put the reason in the test's docstring, and make the test say so.

## Check yourself

1. Why is a text of 2,500 characters a 422 and a body that is not JSON a 400? What does the caller do differently?
2. The model's key has expired and the model answers 401. Which status does your handler answer, and why not 401?
3. Where does the stack trace go now? Find it, by its request id.
