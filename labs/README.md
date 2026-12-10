# Software Engineering with Coding Agents: labs

Sixteen 25-minute labs for the SDAIA Academy course **AE-204 Software Engineering with Coding Agents (هندسة البرمجيات باستخدام وكلاء البرمجة)**. Every lab changes **Hajz (حجز)**, the venue-booking service of **Sahat Digital Services Unit**, a fictional government unit. Each lab starts from its own tagged branch, so none depends on an earlier one.

The labs are done in a terminal, an editor and git. They need `git` and `uv`, a laptop processor, and nothing else: no model is downloaded, and every agent lab runs with a recorded model when you have no key.

## Quick start

```bash
git clone https://github.com/SDAIAAcademy/ae-204
cd coding-agents
uv run labs/kit/setup.py          # builds the workspace beside the course, in hajz-labs
cd ../hajz-labs/hajz
uv run ../lab.py start 1.1        # a fresh branch work/1.1 from the tag start/1.1
uv run pytest                     # 1 failed, 77 passed: that failing test is lab 1.1
```

Each lab page (opened from the course page or from the lab slide) gives the steps. When you are done:

```bash
uv run ../lab.py check 1.1        # is the evidence of the lab there?
```

`lab.py start` refuses to throw work away: commit first, or pass `--discard`. `setup.py --only 2.1` builds one lab; `--to <folder>` puts the workspace somewhere else; `--force` replaces the `hajz` folder of an existing workspace.

## The workspace

| In `hajz-labs/` | What it is |
|---|---|
| `hajz/` | The repository: `main` (tag `v1.4.0`), one branch `lab/<id>` and one tag `start/<id>` per lab, the pull requests of lab 3.3 (`pr/1` to `pr/3`) and the seeded change and its fix of lab 4.1 (`seeded/4.1`, `fix/4.1`) |
| `sanad.py` | Sanad (سند), the coding agent of the labs: one file, standard library only |
| `replays/` | Recorded models, one per agent lab |
| `lab.py` | `start <lab>` and `check <lab>` |
| `ci_local.py` | Runs the steps of a GitHub Actions workflow file on your machine (lab 4.1) |

The kit makes every commit with a fixed author and date, so commit ids are the same on every machine: `main` is at `52051e9`.

## Sanad, the agent

A coding agent is a model in a loop with tools. `sanad.py` is that loop in about 400 lines you can read: eight tools (list, search, read, edit, write, run, fetch, load a skill), a context file (`AGENTS.md`), skills (`.agents/skills/<name>/SKILL.md`), hooks and permissions (`.sanad/config.json`), and a transcript of every run in `.sanad/transcripts/`.

```bash
uv run ../sanad.py --replay ../replays/2.1.json --name 2.1-before   # a recorded model
uv run ../sanad.py "Run the tests and tell me whether they pass"    # a hosted model
uv run ../sanad.py --render .sanad/transcripts/2.1-before.jsonl     # print a transcript
```

**A recorded model** answers with the turns of a file, in order. Some turns are played only when a condition holds (the context file names the test command, a skill exists, the last tool result was a denial), so the recording reacts to what you wrote. It is a recording: it takes the same wrong turns every time, on purpose. A hosted model takes them some of the time.

**A hosted model** is optional. Sanad talks to any endpoint with the chat-completions shape and tool calling:

| Setting | Meaning |
|---|---|
| `SANAD_API_KEY` | your key (or `OPENROUTER_API_KEY`) |
| `SANAD_MODEL` | a model that supports tool calls, for example a free hosted open-weight model |
| `SANAD_BASE_URL` | the endpoint; the default is OpenRouter's |

Free models change often and are sometimes busy: when a run stops with a message about the endpoint, use the recording. The same `AGENTS.md` and skill folders work with other coding agents (goose, OpenCode, Claude Code, Codex, GitHub Copilot); the permission and hook settings have another name and place in each product.

**Sanad's limits are not a sandbox.** Its permissions apply to its own tools: the files it reads and writes, the command prefixes it may run, the hosts its fetch tool may reach. A command it is allowed to run can still do what any program can. Lab 2.3 shows where that matters; a container with its own network rules is the stronger form.

## The labs

| Lab | What you do | AI | Agent run |
|---|---|---|---|
| 1.1 | Annotate a recorded agent run and find its wrong turn | off | the recording, as a stretch |
| 1.2 | Trace a request by hand and fix a failing test (assessed) | off | none |
| 1.3 | A specification with five acceptance criteria | tutor | none |
| 1.4 | A plan with a check for every step | tutor | none |
| 2.1 | A context file under 100 lines; the same task before and after | full | `2.1` twice |
| 2.2 | A skill and a linter hook | full | `2.2` twice |
| 2.3 | A worktree, an allow-list and a secret out of reach | full | `2.3` twice |
| 2.4 | Two plan steps, reviewed one at a time | full | `2.4-step1`, `2.4-step2` |
| 3.1 | Acceptance tests first, protected; the agent makes them pass | tutor, then full | `3.1` |
| 3.2 | Property tests and mutation testing on a pricing rule | tutor | none |
| 3.3 | Three agent pull requests: tier, findings, decision | tutor | none |
| 3.4 | Scan, audit and fix a vulnerable change; read the licences | tutor, then full | none |
| 4.1 | A pipeline that fails on a vulnerable change and passes after the fix | full | none |
| 4.2 | Bisect a regression by hand, then read the agent's diagnosis | off, then full | `4.2` |
| 4.3 | A pull request description and a change note | tutor | none |
| 4.4 | The team's agent-use rules and the capstone choice | tutor | none |

Labs 3.3, 3.4 and 4.1 run a dependency audit, which asks a public vulnerability database and needs the network.

## The case study

Synthetic and deterministic; "today" in the tests is Sunday 1 November 2026. No real person, organisation, phone number or key.

| Part | Where | Contents |
|---|---|---|
| The service | `labs/kit/base/src/hajz/` | 18 modules: an HTTP surface without a framework, validation, the booking service, policy, pricing, time slots, SQLite storage, audit, notices in Arabic and English, a monthly report |
| The data | `seed.py` | 10 venues, 6 customers (an individual, companies, a charity, a government body), 14 bookings |
| The rules | `docs/tariff.md` | weekend and peak surcharges, discounts, a cleaning fee, VAT, the deposit, the refund table |
| The tests | `labs/kit/base/tests/` | 77 tests |
| Mutation tester | `tools/mutate.py` | a small deterministic one; mutmut and Cosmic Ray do the same job with more operators |
| The lab states | `labs/kit/states.py`, `features.py`, `overlay/` | each lab's start as commits on top of `main` |

Roles: the product owner, the maintainer and tech lead, the security engineer, the platform engineer.

## Solutions

One script per lab in `solutions/`. Each builds its own workspace in a temporary folder, does the lab's steps with the reference files in `solutions/files/`, runs the lab's own check and prints PASS.

```bash
uv run labs/solutions/S2_1.py       # one lab
uv run labs/solutions/run_all.py    # all sixteen
```

`solutions/answer_key.md` lists every planted problem, the lab that finds it and the numbers each solution run prints. The solutions use the recorded models.

## Capstone and pre-work

`capstone/` holds the brief, the README template and two more small repositories of the same unit (Mawqif and Dawr), each with three feature requests. `prework/` holds the code-reading drills (predict the output, Parsons problems) to do before Day 1.

**Windows and long folder paths.** If a tool fails with "The filename or extension is too long", keep the virtual environment in a short folder: set `UV_PROJECT_ENVIRONMENT` to a short path before the first `uv run`.
