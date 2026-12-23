# Software Engineering and Integration for AI Services: labs

Sixteen labs for the SDAIA Academy course **AE-204 Software Engineering and Integration for AI Services (هندسة البرمجيات والتكامل لخدمات الذكاء الاصطناعي)**. Every lab changes **the booking service** (خدمة الحجز) for a city's public halls, sports courts and meeting rooms, run by a fictional digital-services unit of a city government (the case organisation), or **the booking assistant** (مساعد طلبات الحجز), the part of it that reads booking requests in people's words with a hosted language model. Each lab starts from its own tagged branch, so none depends on an earlier one.

The labs are done in a terminal, an editor and git. They need `git` and `uv`, a laptop processor, and nothing else: no model is downloaded and no key is needed. The hosted model of the booking assistant is a stand-in that runs on your machine, with faults the labs switch on; the agent labs run with a recorded model when you have no key.

## Quick start

You need [`git`](https://git-scm.com/downloads) and [`uv`](https://docs.astral.sh/uv/getting-started/installation/); `uv` brings Python itself. After installing them, open a new terminal.

**Before Day 1**, build the workspace and run its tests once. The commands are the same in PowerShell, on macOS and on Linux:

```bash
git clone https://github.com/SDAIAAcademy/ae-204
cd ae-204
uv run labs/kit/setup.py
cd ../booking-labs/booking-service
uv run pytest
```

`setup.py` builds the workspace beside the course folder, in `booking-labs`. The first `uv run pytest` downloads the tools; its last line says `77 passed`.

**On Day 1**, in `booking-labs/booking-service`, start the first lab:

```bash
uv run ../lab.py start 1.1
uv run pytest
```

The first command makes a fresh branch `work/1.1` from the tag `start/1.1`. The second prints `1 failed, 77 passed`: that failing test is lab 1.1.

Each lab page (opened from the course page or from the lab slide) gives the steps. When you are done, check that the evidence of the lab is there:

```bash
uv run ../lab.py check 1.1
```

`lab.py start` refuses to throw work away: commit first, or pass `--discard`. `setup.py --only 2.1` builds one lab; `--to <folder>` puts the workspace somewhere else; `--force` replaces the `booking-service` folder of an existing workspace.

## The workspace

| In `booking-labs/` | What it is |
|---|---|
| `booking-service/` | The repository: `main` (tag `v1.4.0`), one branch `lab/<id>` and one tag `start/<id>` per lab, the pull requests of lab 1.3 (`pr/1` to `pr/3`) and the seeded change and its fix of lab 4.2 (`seeded/4.2`, `fix/4.2`) |
| `sanad.py` | Sanad (سند), the coding agent of the labs: one file, standard library only |
| `replays/` | Recorded models of the agent, for labs 1.2 and 4.4 |
| `lab.py` | `start <lab>` and `check <lab>` |
| `ci_local.py` | Runs the steps of a GitHub Actions workflow file on your machine (lab 4.2) |

The kit makes every commit with a fixed author and date, so commit ids are the same on every machine: `main` is at `0f732ad`.

## Sanad, the agent

Coding agents are how you work in this course, not what it teaches. `sanad.py` is a small one: a model in a loop with tools, permissions in `.sanad/config.json` and a transcript of every run in `.sanad/transcripts/`. Use it, or the agent your team already uses, in any lab where the lab page allows it.

```bash
uv run ../sanad.py --replay ../replays/1.2.json --name 1.2          # a recorded model
uv run ../sanad.py "Run the tests and tell me whether they pass"    # a hosted model
uv run ../sanad.py --render .sanad/transcripts/1.2.jsonl            # print a transcript
```

**A recorded model** answers with the turns of a file, in order. Some turns are played only when a condition holds (the context file names the test command, a skill exists, the last tool result was a denial), so the recording reacts to what you wrote. It is a recording: it takes the same wrong turns every time, on purpose. A hosted model takes them some of the time.

**A hosted model** is optional. Sanad talks to any endpoint with the chat-completions shape and tool calling:

| Setting | Meaning |
|---|---|
| `SANAD_API_KEY` | your key (or `OPENROUTER_API_KEY`) |
| `SANAD_MODEL` | a model that supports tool calls, for example a free hosted open-weight model |
| `SANAD_BASE_URL` | the endpoint; the default is OpenRouter's |

Free models change often and are sometimes busy: when a run stops with a message about the endpoint, use the recording. The same `AGENTS.md` and skill folders work with other coding agents (goose, OpenCode, Claude Code, Codex, GitHub Copilot); the permission and hook settings have another name and place in each product.

**Sanad's limits are not a sandbox.** Its permissions apply to its own tools: the files it reads and writes, the command prefixes it may run, the hosts its fetch tool may reach. A command it is allowed to run can still do what any program can.

## The labs

| Lab | What you do | AI | Measured by |
|---|---|---|---|
| 1.1 | Trace a request by hand and fix a failing test (assessed) | off | the tests, your trace |
| 1.2 | Acceptance tests first, protected; the agent makes them pass | tutor, then full | the tests, the transcript |
| 1.3 | Three agent pull requests: tier, findings, decision | tutor | your review |
| 1.4 | Scan, audit and fix a vulnerable change; read the licences | tutor, then full | Bandit, pip-audit |
| 2.1 | An HTTP contract the callers can rely on | full | 8 contract cases |
| 2.2 | Validate model output before it is written; repair once, else review | full | 120 requests |
| 2.3 | One deadline down the chain | full | 24 requests under a deadline |
| 2.4 | Stop the retry storm: one retrying layer, backoff, jitter, budget | full | an outage, rejections, a partial failure |
| 3.1 | Keep every request through an outage: a durable queue | full | 30 jobs, a restart |
| 3.2 | The nightly re-check: batches, rate limit, one connection | full | 100 texts at 20 requests per second |
| 3.3 | Cache the repeats by input; unblock the stream at the gateway | full | 120 requests, a model change, one stream |
| 3.4 | Rotate the key without a restart; nothing secret in logs | full | a rotation, a settings change |
| 4.1 | Green on stubs, red on the hosted model: a contract check | full | pytest, two model versions |
| 4.2 | A pipeline from the lock file that fails on a vulnerable change | full | the local pipeline runs |
| 4.3 | Shadow the new extractor behind a facade, then move one slice | full | 120 compared requests |
| 4.4 | Roll back, then bisect a regression and read the agent's diagnosis | off, then full | the tests, the bisection |

Labs 1.3, 1.4 and 4.2 run a dependency audit, which asks a public vulnerability database and needs the network.

### The booking assistant and its stand-in model

Labs 2.1 to 4.1 and lab 4.3 start from a branch that adds the booking assistant (`src/booking/assist/`, described in `docs/assist.md` of the workspace). Its hosted model is a stand-in (`standin.py`) that speaks the chat-completions shape over HTTP on `127.0.0.1`, needs no key and answers the same request the same way every time. It makes the mistakes of a real model on a fixed share of requests and takes faults you switch on: slow answers, an outage, a rate limit, a new model version. `tools/measure.py <lab>` runs the lab's traffic against it and prints the numbers; `lab.py check` runs the same tool. Times move by a few milliseconds between laptops; counts do not, except the refusals of lab 3.2 before the fix, which depend on the speed of your machine.

## The case study

Synthetic and deterministic; "today" in the tests is Sunday 1 November 2026. No real person, organisation, phone number or key.

| Part | Where | Contents |
|---|---|---|
| The service | `labs/kit/base/src/booking/` | 18 modules: an HTTP surface without a framework, validation, the booking service, policy, pricing, time slots, SQLite storage, audit, notices in Arabic and English, a monthly report |
| The data | `seed.py` | 10 venues, 6 customers (an individual, companies, a charity, a government body), 14 bookings |
| The rules | `docs/tariff.md` | weekend and peak surcharges, discounts, a cleaning fee, VAT, the deposit, the refund table |
| The tests | `labs/kit/base/tests/` | 77 tests |
| The booking assistant | `labs/kit/overlay/assist/` | the integration service, its stand-in model, the measuring tool, stub recordings and the contract-check fixture |
| The lab states | `labs/kit/states.py`, `features.py`, `overlay/` | each lab's start as commits on top of `main` |

Roles: the product owner, the maintainer and tech lead, the security engineer, the platform engineer.

## Solutions

One script per lab in `solutions/`. Each builds its own workspace in a temporary folder, does the lab's steps with the reference files in `solutions/files/`, runs the lab's own check and prints PASS.

```bash
uv run labs/solutions/S2_1.py       # one lab
uv run labs/solutions/run_all.py    # all sixteen
```

`solutions/answer_key.md` lists every planted problem, the lab that finds it and the numbers each solution run prints. The solutions use the recorded models and the stand-in model; `solutions/assist_fixes.py` holds the changes of the booking-assistant labs.

## Capstone and pre-work

`capstone/` holds the brief, the README template and three requests for the booking assistant to choose from. `prework/` holds the code-reading drills (predict the output, Parsons problems) to do before Day 1, with the setup above. The opening of Day 1 ends with a ten-minute entry quiz on the same kinds of question, on paper, before session 1. It is a self-check and carries no marks.

**Windows and long folder paths.** If a tool fails with "The filename or extension is too long", keep the virtual environment in a short folder: set `UV_PROJECT_ENVIRONMENT` to a short path before the first `uv run`.
