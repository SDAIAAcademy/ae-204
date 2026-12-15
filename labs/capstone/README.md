# Capstone: harden one model-backed integration

You take one request for the booking assistant from idea to a change that holds up under faults, you
measure it before and after, and you defend it live: eight minutes, then four minutes of
questions. A coding agent may write code and tests with you; you own every merged line and
every number in your README.

## Choose a request

Three requests are in [`booking-assistant-REQUESTS.md`](booking-assistant-REQUESTS.md): a notification to the portal, a
second model during an outage, and a streamed summary for staff. Choose one. An approved
open-source service that calls a model is the fourth option: agree the issue with your trainer
by the end of Day 4.

Start from your lab workspace: make a branch from the tag `start/2.1` (the booking assistant as it was
before the labs) and bring in what your request needs from your own lab branches of Days 2 to
4 (`work/2.1` to `work/4.3`); combining them is part of the work. Then copy the repository into a public repository of your own, or open a pull
request to the approved project.

    uv run pytest                          # green before you change anything
    uv run python tools/measure.py 2.4     # the measuring tool you extend

## What the repository must hold

| Criterion | Evidence | Weight |
|---|---|---|
| Contract, status codes and validation before writes | the API of your change with its status codes and error bodies; model output checked before anything is written; request and version ids recorded | 20 |
| Deadlines, retries, queues and limits | a deadline passed down; one retrying layer with backoff, jitter and a budget; a queue or a rate limit where the request needs one; the load your retries add, calculated | 25 |
| Caching, configuration and secrets | what is cached and under which key, or why nothing is; settings read at run time; the key in a secret store and in no log | 15 |
| Tests, contract checks and pipeline | tests on stubs, a contract check against the hosted (or stand-in) model, a pipeline that installs from the lock file and ran on your repository | 25 |
| Measured evidence and the defence | a scenario of your own in `tools/measure.py`, its numbers before and after in the README, and each design decision with its reason | 15 |

Use [`TEMPLATE_README.md`](TEMPLATE_README.md) for the README of your repository.

## The defence

- Eight minutes: the request and your criteria, the fault you injected and the numbers before
  and after, one design decision you took against the agent's first proposal.
- Four minutes of questions, without an assistant. The assessor selects a diff from your
  history and asks you to explain it, and names a fault (the model slow, down, or limiting
  you) and asks what your measuring tool will report.

## Rules

- No key from a real model provider is needed. If you use a hosted model for the agent, use
  a free one, say which in the README, and keep its key out of the repository and the logs.
- Synthetic data only: the traffic generator's requests and customer codes such as C-0412.
  No personal data goes to any model.
- An agent may write code and tests. It does not merge, it does not change your measuring
  scenario, and it does not edit the tests that are your acceptance contract.
