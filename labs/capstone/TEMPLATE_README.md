# (the change, in one line)

Request: (1, 2 or 3 of booking-assistant-REQUESTS.md, or the open-source issue).
Agent: (which one, or none). Model for the agent: (which one, hosted where).

## Criteria

| Criterion | How it is measured | Before | After |
|---|---|---|---|
| (for example: no notification is sent twice during a 5-minute portal outage) | (scenario in tools/measure.py) | | |

## The fault and the numbers

Fault injected: (stand-in setting or your own). Command: `uv run python tools/measure.py ...`

| Measure | Before | After |
|---|---|---|
| | | |

## Design decisions

| Decision | Alternatives | Why this one |
|---|---|---|
| | | |

## Contract

Routes, status codes and error bodies; what is validated before a write; ids recorded.

## Deadlines, retries, queues and limits

The deadline and how it is passed down; which layer retries, with which backoff, jitter and
budget; the extra load retries add, calculated; queue or pacing if any.

## Caching, configuration and secrets

What is cached and under which key (or why nothing is); what is read at run time; where the
key lives, how it is rotated, and how you checked that no log holds it.

## Tests, contract checks and pipeline

Tests on stubs (count). Contract check (command, pinned version). Pipeline (file, last run,
installs from the lock file).

## What I would do next

(One improvement, and how you would measure it.)
