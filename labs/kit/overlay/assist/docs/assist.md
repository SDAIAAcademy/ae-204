# The booking assistant

The booking assistant turns a booking request written in people's words, in Arabic or English, into a
draft booking that staff confirm. The citizen portal and the staff app call it over HTTP; it
calls a hosted language model to read the request.

    portal / staff app  --HTTP-->  the booking assistant  --HTTP-->  hosted model
                                   |
                                   +-- SQLite: drafts, review queue, jobs, comparisons

In this repository the hosted model is a stand-in (`src/booking/assist/standin.py`): it runs on
this machine, needs no key from any provider and answers the same request the same way every
time. Its faults (slow, down, rate-limited, a new version) are switched on by the labs and by
`tools/measure.py`, so a number you measure is the number your neighbour measures.

## The API

| Method and path | Answer |
|---|---|
| `POST /v1/booking-requests` `{"text", "customer"}` | 201 and the draft |
| `GET /v1/booking-requests/<id>` | 200 and the draft |
| `POST /v1/jobs` `{"text", "customer"}`, header `Idempotency-Key` | 202 and a job id |
| `GET /v1/jobs/<id>` | 200 and the job |
| `GET /healthz` | 200 |

## The modules, and the lab that changes each

| Module | What it does | Lab |
|---|---|---|
| `service.py` | the HTTP contract: routes, status codes, request ids | 2.1 |
| `schema.py`, `extract.py` | the draft's shape; checking, repair and review | 2.2 |
| `deadline.py`, `service.py` | the caller's deadline, passed down | 2.3 |
| `retry.py` | retry policies per layer, backoff, jitter, budget | 2.4 |
| `jobs.py` | the durable queue and its worker | 3.1 |
| `recheck.py` | the nightly re-check: batches, pacing, one connection | 3.2 |
| `cache.py`, `gateway.py` | answers cached by input; the gateway in front of streams | 3.3 |
| `settings.py`, `secret_store.py`, `client.py` | settings read at run time; the key from the store | 3.4 |
| `tests/assist`, `tests/contract` | stubs on every change; contract checks on the hosted model | 4.1 |
| `facade.py`, `legacy.py` | moving request parsing from the legacy parser, slice by slice | 4.3 |

`client.py` is the caller's side of one model call (AE-203); `traffic.py` makes the requests
the labs send; `store.py` keeps the rows.

## Commands

    uv run python tools/measure.py 2.4           # measure a lab's faults
    uv run python tools/assist.py standin        # the stand-in model, by hand
    uv run python tools/assist.py serve          # The booking assistant, by hand
    uv run pytest                                # tests on stubs
    uv run pytest -m contract                    # contract checks on the hosted model
