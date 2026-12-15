# Answer key for the trainer

Every planted problem of the booking-service repository and of the booking assistant, the lab that finds it, and the
numbers each solution run prints. All of it is synthetic and built by `labs/kit/setup.py`; the
numbers below come from running `labs/solutions/run_all.py` and `tools/measure.py`.

## Planted in the base repository (the `main` branch)

| Problem | Where | Found in |
|---|---|---|
| The README is out of date: a framework, folders and a test command that do not exist; wrong weekend days and charity discount | `README.md` | fixed by `pr/1` in lab 1.3 |
| A pinned dependency with known vulnerabilities, `jinja2==3.1.2` (five advisories; the last is fixed in 3.1.6) | `pyproject.toml`, `requirements.txt`, `uv.lock` | labs 1.4 and 4.2 |
| No pipeline | | lab 4.2 |
| No test for two slots that touch | `tests/test_timeslots.py` | lab 1.1 |
| No test with half hours | `tests/test_pricing.py` | lab 4.4 |

## Planted in the booking assistant (the branch that adds it, used from lab 2.1)

The stand-in model (`src/booking/assist/standin.py`) makes the same mistakes on the same requests
every time: dates written DD/MM/YYYY, attendees as "about N", a missing venue, a slow answer on
every fourth call, outages, a rate limit of 20 requests a second, a 30 ms cost for each new
connection, and a "latest" alias that moves to a version with a different output shape.

| Problem | Where | Found in |
|---|---|---|
| Every error is a 500 with a stack trace; no request id, model version or prompt version | `service.py` | lab 2.1 |
| Model output written without validation | `extract.py`, `schema.py` | lab 2.2 |
| A fixed 5 s timeout; the caller's deadline is ignored; drafts written after the caller gave up | `service.py`, `client.py`, `deadline.py` | lab 2.3 |
| Retries at three layers, 4 attempts each, fixed delay, no jitter, every error retried, no budget | `retry.py` | lab 2.4 |
| An in-memory queue without idempotency keys | `jobs.py` | lab 3.1 |
| One request per text, a new connection each, no pacing | `recheck.py` | lab 3.2 |
| No cache; the gateway buffers the stream | `cache.py`, `gateway.py` | lab 3.3 |
| Settings read once; the key read once, kept in `assist.json`, written to the log and to error bodies | `settings.py`, `client.py` | lab 3.4 |
| Tests on recordings only; the model alias "latest" | `tests/assist/`, `assist.json` | lab 4.1 |
| A legacy parser to replace, with no comparison kept | `facade.py`, `legacy.py` | lab 4.3 |

## Per lab

| Lab | Start state adds | Expected |
|---|---|---|
| 1.1 | `overlaps` compares with `<=` (commit "Tidy the comparison helpers in timeslots"); a failing API test; ticket 0398 | 1 failed, 77 passed at the start (`assert 409 == 201`). Path: api, validation, service, policy, service, timeslots. 79 passed after the fix and the new unit test |
| 1.2 | `AGENTS.md`; the closures specification | Reference: 8 acceptance tests, 6 fail and 2 pass before the feature. The agent tries to write `tests/acceptance/conftest.py` (mark all as expected failures): denied. Then 85 passed |
| 1.3 | `AGENTS.md`, the review checklist; branches `pr/1`, `pr/2`, `pr/3` | pr/1: low, merge, no problem. pr/2: high, reject (or revise): a key in the code, `requests==2.25.1` with known vulnerabilities, a name and a phone number in the audit trail. pr/3: high, revise (or reject): a government body with under 24 hours of notice loses its refund, and the test that covered it was changed from 5 to 30 hours. Five problems; four must be found. All three branches have green tests |
| 1.4 | `AGENTS.md`; an agent's archive feature | Bandit: B602 (shell with the caller's label), B105 (the token), B404. pip-audit: jinja2 3.1.2. pip-licenses: Jinja2 and MarkupSafe under BSD licences. After the fix: Bandit clean, no known vulnerabilities, 79 passed. The token stays in the history and must be replaced |
| 2.1 | the booking assistant | 0 of 8 contract cases pass. After: 8 of 8 (400 invalid_json, 422 text_missing and text_too_long, 404, 503 with Retry-After, 504, 502, 500 without a trace; request id in body and header; model and prompt versions) |
| 2.2 | the booking assistant | 120 requests: 120 drafts, 9 invalid, 0 in review, 120 rows without ids, 120 model calls. After: 118 drafts, 0 invalid, 2 in review, 0 without ids, 129 calls (9 repair calls, 7 repaired) |
| 2.3 | the booking assistant | 24 requests with an 800 ms deadline: 18 answered, 6 not in time, 6 orphan drafts, about 5,500 ms of model time after the callers gave up. After: 18 x 201, 6 x 504, 0 orphans (the check allows 1 under heavy load), 0 ms after give-up, 5 model calls stopped |
| 2.4 | the booking assistant | Attempts 4, 4, 4: an outage of 20 requests makes 1,280 model calls; 10 rejected requests 640 calls; 100 retries in the same 10 ms. After: 1, 1, 3 with backoff, jitter, retry only on 429, 500, 502, 503, 504 and timeouts, budget 10%: 22 calls, 10 calls, 198 of 200 with 220 calls, at most 18 retries in 10 ms |
| 3.1 | the booking assistant | 8 drafts with 3 duplicates; 25 jobs lost on restart. After (SQLite queue, unique idempotency key, backoff, dead after 5 attempts or a 4xx): 5 drafts, 0 duplicates, 25 of 25 completed, 1 dead (the blank request) |
| 3.2 | the booking assistant | 100 requests, 100 connections, 19 to 40 refused with 429 (depends on the laptop), 3 to 4.7 s. After (batches of 50, pacing, keep-alive): 2 requests, 1 connection, 0 refused, about 0.4 s |
| 3.3 | the booking assistant | No cache: 120 calls. Raw-text key: 88 calls, 32 hits, 15 old-model answers, 10 old-prompt answers. Reference key (normalised text, model version, prompt version): 92 calls, 28 hits, 0 stale. Gateway first byte 490 to 910 ms (with the last byte), buffering off 80 to 120 ms |
| 3.4 | the booking assistant | Timeout change ignored (5.0 s), 10 of 10 calls fail after the old key is revoked, 31 copies of a key in the log and error bodies, key in `assist.json`. After: 1.5 s, 0 failures, 0 copies, no key in the file |
| 4.1 | the booking assistant | Stubs: 80 passed. Contract check with "latest": 4 failed; pinned m-2026-09: 4 passed; `BOOKING_CONTRACT_MODEL=m-2026-11`: 4 failed |
| 4.2 | `AGENTS.md`; Jinja2 already at 3.1.6; branches `seeded/4.2`, `fix/4.2` | The reference workflow has six run steps and passes. With `seeded/4.2` merged it fails at the security scan (the tests pass; the audit does not run). With `fix/4.2` merged it passes |
| 4.3 | the booking assistant | 120 comparisons kept. English: all six fields agree on 91%, the seven disagreements are planted model mistakes. Arabic: 0% on hours, attendees and purpose (the legacy parser knows English words only). Reference decision: move English in steps of 10%, keep Arabic on the legacy path until the new path is compared there, switch back if agreement falls below the threshold |
| 4.4 | Ten commits and ticket 0412; the fourth, "Refactor quote: name the hours of the booking", charges whole hours only | First decision: roll back to `v1.4.0` (nothing in the data changed shape). The regression test fails with `assert 9000 == 13500`. `git bisect run` names that commit. The recorded agent blames the newest commit on the file after 4 tool calls and no test. 78 passed after the fix |

## What the checks cannot judge

`lab.py check` reads files, the history, the transcripts and the numbers of `tools/measure.py`.
It cannot judge whether a trace is right in substance (1.1 is marked by you, 10 points, on the
lab page), whether a review's reasons hold (1.3: it looks for the words that name each seeded
problem), or whether a migration rule or a rollback decision is well argued (4.3, 4.4).

## Recorded models

The recordings in `labs/replays/` are written by `labs/kit/recordings.py` from the same edits
the lab states are built from. They are scripted: no model produced them. Their wrong turns
(an attempt on the tests in 1.2, a guess without evidence in 4.4) are there to be found. The
stand-in model of the booking assistant is a program, not a recording: its answers and faults follow
from the request text and its settings.
