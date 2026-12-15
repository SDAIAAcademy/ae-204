---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.2.0"
lab: "4.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D4_1_green_stubs_red.html"
---

# Lab 4.1 · Green on stubs, red on the hosted model

Run the stub tests, write a contract check that calls the hosted model, watch it fail on the provider's new version, then pin the version and refresh the recorded answers.

Day 4 · Session 1: Stubs and contract checks against the hosted model

### Goal

The booking assistant's tests run on stubs: replies of the hosted model recorded once. They are green. Overnight the provider moved its "latest" alias to a new model version. Write a contract check that calls the hosted model, watch it fail where the stubs cannot, then pin the version and refresh the recordings from it.

## What you need

- The workspace; the lab starts from `start/4.1`: the booking assistant, the stub tests in `tests/assist/` with their recordings, and a fixture in `tests/contract/conftest.py` that starts the hosted model as its provider runs it today
- In this course the hosted model is the stand-in: it runs on your machine and needs no key. In production a contract check calls the provider, with a key from the pipeline's secrets
- AI policy: full. An agent may draft the check; the list of what it asserts is yours

### Run the stub tests 3 min

```bash
# file: terminal
uv run ../lab.py start 4.1
uv run pytest
cat assist.json
head -12 tests/assist/recordings.json
```

All tests pass. Read `tests/assist/conftest.py`: the stub answers from `recordings.json`. Which model version were the recordings made from, and which version does `assist.json` ask for in production?

### Write the contract check 8 min

Create `tests/contract/test_hosted_model.py`. It asks the hosted model the four requests of `tests/assist/recordings.json`, with the version from `assist.json` unless the variable `BOOKING_CONTRACT_MODEL` names another, and asserts what `extract.py` relies on in each answer. The frame:

```python
# file: tests/contract/test_hosted_model.py
import json
import os
from pathlib import Path

import pytest

from booking.assist import settings
from booking.assist.client import ModelClient
from booking.assist.extract import content_of, messages_for
from booking.assist.schema import KEYS

pytestmark = pytest.mark.contract
ROOT = Path(__file__).resolve().parents[2]
MODEL = os.environ.get("BOOKING_CONTRACT_MODEL") or settings.load(ROOT / "assist.json").model
CASES = ...  # the four request texts in tests/assist/recordings.json

@pytest.mark.parametrize("text", CASES)
def test_the_hosted_model_keeps_the_contract(hosted, text):
    reply = ModelClient(hosted.url, model=MODEL).chat(messages_for(text))
    ...  # your assertions
```

Assert the shape, not the wording: the version that answered is the version asked for; the answer finished; the content parses as JSON as it stands, with no code fence to strip; it has exactly the six keys of `KEYS`; the venue and the date have their formats; the hour, the hours and the attendees are whole numbers. Then run both kinds of test:

```bash
# file: terminal
uv run pytest
uv run pytest -m contract
```

The plain run skips the contract check. The second run calls the hosted model. Read why each case fails.

### Run it against the new model version 4 min

Name a version explicitly, first the one the recordings came from, then the provider's newest:

```bash
# file: terminal (bash)
BOOKING_CONTRACT_MODEL=m-2026-09 uv run pytest -m contract
BOOKING_CONTRACT_MODEL=m-2026-11 uv run pytest -m contract
```

```powershell
# file: terminal (PowerShell)
$env:BOOKING_CONTRACT_MODEL="m-2026-11"; uv run pytest -m contract
Remove-Item Env:BOOKING_CONTRACT_MODEL
```

Which assertions fail for m-2026-11? Write down the two changes in its answers. In PowerShell, remove the variable before you go on: while it is set, every `uv run pytest` runs the contract check against that version.

### Pin the version; refresh the recordings 6 min

In `assist.json`, replace `"latest"` with the version the code was built for. Then record the stubs again from the pinned version and run everything:

```bash
# file: terminal
uv run pytest -m contract
uv run python tools/record.py
git diff --stat
uv run pytest
```

Create `notes/4.1-contract.md`: what m-2026-11 changed and what it would have done to the review queue, the version you pinned, what must be true before the pin moves to m-2026-11, and when the contract check runs.

### Check and commit 4 min

```bash
# file: terminal
git add -A
git commit -m "Pin the model version; add a contract check against the hosted model"
uv run ../lab.py check 4.1
```

The check runs your contract check for the pinned version, where it must pass, and for m-2026-11, where it must fail.

### ✱ Stretch

Write the change that lets the service accept the new version: `extract.py` strips a code fence, and you decide whether hours written as text may become a number or must go to repair. Then write the contract result that must come first: the check passing for both m-2026-09 and m-2026-11, before anyone moves the pin. Leave the pin where it is.

## Check yourself

1. The stub tests stayed green the whole time. What in production would have told you that the model had changed?
2. Why does the contract check not run on every push, and what should it report when the provider cannot be reached?
3. Had you refreshed the recordings while `assist.json` still said "latest", what would the stub tests have said?
