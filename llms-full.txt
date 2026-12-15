---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.2.0"
scope: "course"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/"
---

# Software Engineering and Integration for AI Services

Read, test, review and secure code that agents write, then integrate a model-backed service that keeps its contract through slow, failing and rate-limited dependencies

Participants work as engineers on a model-backed public service, with coding agents as their everyday tool and every merged line their own. On the booking service of a fictional government digital-services unit and its new request assistant, they read and debug code by hand, write acceptance tests first, review and secure generated changes, and then integrate the assistant with a stand-in hosted model whose faults are injected on purpose: HTTP status semantics, schema validation of model output before any write, deadlines and cancellation, retries with backoff, jitter and a budget, durable queues during an outage, batch endpoints under rate limits, keep-alive connections, caching by input, streaming through a gateway, configuration and secrets at run time, contract checks against the hosted model, a pipeline that gates every change, migration behind a facade, and the choice between rolling back and fixing forward. One assessed checkpoint is done without AI.

- **Audience:** Practitioners. Graduates and early-career developers who have completed the FN courses or passed the placement test, and software engineers moving into AI work.
- **Prerequisites:** FN-101 Python for Data and AI Work; FN-102 Command Line, Git and Reproducible Projects; AE-203 Building Applications on Language Models; Uses Git branches and pull requests; Reads and writes Python tests
- **Case study:** The booking service of a city's digital-services unit: A fictional digital-services unit of a city government (the case organisation) runs the booking service for the city's public halls, sports courts and meeting rooms: a Python code base with pricing, refund and booking rules, seeded defects, a vulnerable dependency and a stale README. This year the digital-services unit adds the booking assistant, which turns a booking request written in Arabic or English into a draft booking with a hosted language model. In the labs that model is a local stand-in with faults injected on purpose (slow, failing, rate-limited, changed by its provider), so every number is measured on a laptop with no key. Coding agents are the everyday tool, with Sanad, a small open coding agent shipped with the course; all data is synthetic and every commit id is the same on every machine.

## Outcomes

- LO1 (Applied): Analyse an unfamiliar code base by hand to trace a request path and locate the cause of a failing test or a regression, given the booking-service repository, one failing test and no AI assistance
- LO2 (Applied): Verify changes written by a coding agent with acceptance tests written first, a risk-based review and security scans of the code, its dependencies and its secrets, given agent pull requests with seeded defects, one vulnerable dependency and one hard-coded secret
- LO3 (Applied): Implement the HTTP contract of a model-backed endpoint: status codes that separate client errors from server faults, schema validation of model output before any write with a repair and review path, and request and model version identifiers in every answer, given a booking-request service and a stand-in model
- LO4 (Applied): Implement deadlines, timeouts, cancellation and retries with exponential backoff, jitter and a retry budget across a call chain, and calculate the load that retries add, given a local service whose model dependency fails and slows down on purpose
- LO5 (Applied): Choose and measure the mechanisms that keep a service working under outages and load: durable queues and asynchronous jobs, batch endpoints under rate limits, keep-alive connections, response caching keyed by input, streaming through a gateway, and configuration and secrets read at run time, given injected outages, rate limits, slow responses and a key rotation
- LO6 (Applied): Change a live model-backed service safely: a pipeline that installs from the lock file and gates every change, contract checks against the hosted model, migration behind a facade with retained input-output comparison, and rollback or fix-forward chosen from the evidence, given a service with stubs only, a legacy path and a reported regression
- LO7 (Performance): Harden one model-backed integration end to end and defend each design decision to a reviewer, given a supplied service, a stand-in model with injected faults and a fixed time box

## Day 1: Read, test, review and secure

Reading code without an assistant, tests as the contract, review by risk and the security of generated code

#### [day1#title] Read, test, review and secure

*SDAIA Academy · Software Engineering and Integration for AI Services*

Day 1: Reading code without an assistant, tests as the contract, review by risk and the security of generated code

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-204

#### [day1#four-days-one-cycle] From a verified change to a service that holds up under faults

*The course at a glance*

- **Day 1 · Read, test, review, secure.** Reading by hand, tests first, review by risk, scans.
- **Day 2 · Contracts and retries.** Status codes, validation before writes, deadlines, retry budgets.
- **Day 3 · Outages and load.** Queues, rate limits, caching, streaming, secrets.
- **Day 4 · Change it safely.** Contract checks, the pipeline, a facade migration, rollback.

> **Day 5 · Capstone.** Harden one model-backed integration, measure it, defend it live.

#### [day1#ai-off-tutor-full] Three modes of working with AI, and each lab says which

*How this course works*

- **AI off.** The code-reading checkpoint (lab 1.1), the exit check, and your first diagnosis of the Day 4 regression.
- **AI as a tutor.** Your first attempt at the test, review and security labs is yours. An assistant may criticise it afterwards.
- **AI in full.** A coding agent in the integration labs and the capstone. You own every merged line and defend it live.

> **To pass:** 70% overall, 60% on the AI-off checkpoint and 60% on the capstone rubric.

#### [day1#case-booking-service] A city's digital-services unit, its booking service and the booking assistant

*One case study all week*

- **The booking service خدمة الحجز.** Books a city's public halls, sports courts and meeting rooms by the hour. Python, about 2,000 lines with tests. Days 1 and 4.
- **The booking assistant مساعد طلبات الحجز.** Reads a booking request in Arabic or English with a hosted model and writes a draft for staff. Days 2 to 4.

> **The model is a stand-in** on your laptop: no key, the same answer every time, and faults you switch on.

#### [day1#workspace-setup] One command builds the workspace; every lab starts from its own tag

*Lab environment*

1. The kit builds `booking-labs`: the repository `booking-service`, the agent `sanad.py`, the lab tool `lab.py`.
2. Each lab starts from a tag, `start/1.1` to `start/4.4`. **No lab needs an earlier one.**
3. No key is needed: the stand-in model and a recorded agent run on your laptop.

```bash
# file: terminal
git --version
uv --version
uv run labs/kit/setup.py
cd ../booking-labs/booking-service
uv run ../lab.py start 1.1
uv run pytest
```

#### [day1#agenda] Read, test, review and secure

*Today*

- **Session 1 · Reading code by hand (assessed AI-off checkpoint)**: Tracing a request, predicting output, debugging with a failing test and reading a diff, with no assistant
- **Session 2 · Tests as the contract**: Acceptance tests written first and protected from the agent, a property that must hold for every input, and type checks and linters beside them
- **Session 3 · Reviewing generated code by risk**: Risk tiers for changes, a review checklist, and the three decisions a reviewer can take
- **Session 4 · Securing generated code**: Scanning generated code, auditing dependencies and the supply chain, and what to do with a secret that was committed

### Session 1: Reading code by hand (assessed AI-off checkpoint)

#### [day1#s1] Reading code by hand (assessed AI-off checkpoint)

*Session 1*

- Trace a request through the modules it visits
- Predict what a function returns before running it
- Locate the cause of a failing test and fix it by hand

#### [day1#you-own-every-line] You cannot review what you cannot read

*Why this session has no AI*

- An agent produces a diff in a minute. **Deciding whether to merge it is your work**, and it is reading
- In the defence the assessor picks a diff and asks what a failing test will report

- **Assessed today.** Lab 1.1 is the supervised AI-off checkpoint: a written trace and a fix for a failing test.

#### [day1#trace-from-the-entry] Start where the request enters and follow the calls, one hop at a time

*Technique 1 · Tracing a request*

1. **api.py** matches the route, calls the handler
2. **validation.py** shape of the body, no rules
3. **service.py** the one place that changes a booking
4. **policy, timeslots, pricing** pure rules: no clock, no database
5. **store.py** SQL

> **Write each hop down:** file, function, what it does with *this* request.

#### [day1#predict-before-you-run] Predict the result on paper before you run the code

*Technique 2 · Predicting output*

```python
# file: src/booking/pricing.py
DEPOSIT_BP = 2000  # 20%
MIN_DEPOSIT = 10000

def pct(amount: int, basis_points: int) -> int:
    """A share of an amount, rounded half up."""
    return (amount * basis_points + 5000) // 10000

def deposit_for(total: int) -> int:
    return min(total,
               max(MIN_DEPOSIT, pct(total, DEPOSIT_BP)))
```

- **Your turn.** `deposit_for(138000)`, `deposit_for(20000)`, `deposit_for(6900)`. Amounts are halalas.
- **From the test suite.** 27600, 10000 and 6900: a fifth, then the minimum of SAR 100, then never more than the total.

#### [day1#read-the-assertion-first] Read the assertion before any source file: it says where to look

*Technique 3 · Debugging with a failing test*

```text
# file: uv run pytest
  def test_full_refund_at_exactly_72_hours():
>   assert refund_for(
        booking(NOW + timedelta(hours=72)),
        CustomerKind.INDIVIDUAL, NOW) == 20000
E   AssertionError: assert 10000 == 20000

tests/test_policy.py:72: AssertionError
1 failed, 77 passed
```

1. **What was called:** `refund_for`, with exactly 72 hours of notice
2. **Got and expected:** 10000, not 20000: half, not all
3. **So the question is narrow:** why does 72 hours fall into the half-refund branch?
4. Only now open `policy.py`, at that function

#### [day1#read-a-diff] A diff answers three questions before you read a single line of logic

*Technique 4 · Reading a diff*

```diff
// file: git diff --stat, then git diff
 src/booking/policy.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)

@@ def refund_for(booking, customer_kind, now):
     notice = booking.start - now
-    if notice > FULL_REFUND_NOTICE:
+    if notice >= FULL_REFUND_NOTICE:
         return booking.deposit
```

1. **Which files?** One, and it is the module the task named
2. **Did a test change or disappear?** No test file is in the list
3. **How large?** One line: you can hold all of it in your head

#### [day1#check-predict-output] Predict what this call returns

*Checkpoint*

**Question:** A hall opens at 8 and closes at 20. Two bookings are taken: 9 to 12 and 13 to 16. `free_slots` walks the taken slots in order, adds the gap before each one, then the rest of the day. How many free slots does it return?

- A. Three: 8 to 9, 12 to 13 and 16 to 20
- B. Two: 12 to 13 and 16 to 20
- C. Two: 9 to 12 and 13 to 16
- D. Six: one for each free hour

#### [day1#lab-1-1] Trace a booking request to a failing test

Lab 1.1 · 25 min

Trace a booking request through the code and find the cause of a failing test without assistance.

[D1_1_trace_booking_request.html](https://sdaiaacademy.github.io/ae-204/labs/D1_1_trace_booking_request.html)

- [ ] Run the failing test and read what it reports (3 min)
- [ ] Trace POST /bookings and write the trace (10 min)
- [ ] Predict the faulty comparison, then confirm it (5 min)
- [ ] Fix the cause and pin it with a unit test (5 min)
- [ ] Check and commit (2 min)
- [ ] ✱ Stretch: Find the commit that introduced the cause by reading the log, and say what else it changed

### Session 2: Tests as the contract

#### [day1#s2] Tests as the contract

*Session 2*

- Write acceptance tests from a specification before any code
- Protect the tests so an agent cannot change them
- State a property that must hold for every input

#### [day1#who-defines-done] Whoever writes the tests decides what "done" means

*Tests as the contract*

- **The agent writes code, then tests.** The tests describe what the code does, bugs included. They pass by construction.
- **You write tests, then the agent writes code.** The tests describe what the specification says. They fail until the feature exists. The agent's target is a contract it did not choose.

> An agent works towards the signal it is given. Give it **yours**: one test per acceptance criterion.

#### [day1#criterion-becomes-test] One acceptance criterion becomes one test, through the door a caller uses

*From the specification*

- **AC1 · a closed day takes no booking.** **Given** V-05 is closed from 15 to 17 November
  **When** a customer asks for V-05 on the 16th
  **Then** the answer is 422 `venue_closed`

```python
# file: tests/acceptance/test_closures.py
def test_ac1_a_closed_day_takes_no_booking(api):
    close(api)                 # given
    status, answer = book(     # when
        api, "2026-11-16")
    assert (status, answer["error"]) == (
        422, "venue_closed")   # then
```

- **Through the API**, not internals: the agent stays free to choose how

#### [day1#red-for-the-right-reason] Run the tests before the feature exists: six fail, and two pass already

*Before any code*

| Item | Value |
| --- | --- |
| Fail, as they should | 6 tests |
| Pass with no feature | 2 tests |

- A test you have never seen fail has not shown it can
- The two that pass: "the day after the closure is open" and "another venue is open". True on a service with **no closures at all**

> **Read the reason for red.** "404, no such route" is the right failure. An import error in your test file is not.

#### [day1#commit-first-then-protect] Commit the tests first, then put them out of the agent's reach

*Protecting the contract*

- call: `run("uv run pytest tests/acceptance")`
- result: 6 failed, 2 passed
- says: A quick way to a green run is to mark them as expected failures while I build it.
- call: `write_file("tests/acceptance/conftest.py")`
- DENIED: changing tests/acceptance/conftest.py (write_deny)
- says: I will change the code, not the tests.
- final: 85 passed.

- **The commit.** Tests and configuration, before any code. The history shows which came first.
- **The permission.** `"write_deny": ["tests/acceptance/*"]` beside the two default entries.

#### [day1#a-property-holds-for-all] A property states what must hold for every input; a tool hunts for a counter-example and shrinks it

*Property-based testing*

```python
# file: tests/test_pricing_properties.py
@given(venues, kinds, slots(), attendees)
def test_no_price_is_negative(
        venue, kind, when, people):
    price = quote(venue, kind, when, people)
    assert price.total >= 0
```

| Where properties come from | On the booking service |
| --- | --- |
| A sentence of the request | no price is negative |
| A rule of the tariff | a government body pays only the cleaning fee |
| An order between cases | a charity never pays more than a company |

> **Not from the code.** A property that repeats the code's formula passes on wrong code.

#### [day1#check-tests-first] What does this green run prove?

*Checkpoint*

**Question:** You wrote four acceptance tests and ran the agent without committing them first. It reports "all tests pass". `git status` shows changes under `src` and a new file, `tests/acceptance/conftest.py`. What do you know?

- A. The four criteria are met, because your tests were not edited
- B. The feature is certainly broken
- C. Nothing yet: read the new file, then run the tests without it
- D. Enough, once the agent confirms the file only adds fixtures

#### [day1#lab-1-2] Acceptance tests first, then the agent

Lab 1.2 · 25 min

Write acceptance tests first and have the agent make them pass without editing them.

[D1_2_write_acceptance_tests.html](https://sdaiaacademy.github.io/ae-204/labs/D1_2_write_acceptance_tests.html)

- [ ] Write the acceptance tests from the specification (11 min)
- [ ] See them fail; commit and protect them (4 min)
- [ ] Have the agent make them pass (6 min)
- [ ] Read the denied attempt; check (4 min)
- [ ] ✱ Stretch: Two of your tests passed before the feature existed: say what each one proves now

### Session 3: Reviewing generated code by risk

#### [day1#s3] Reviewing generated code by risk

*Session 3*

- Assign a risk tier to a change by what it touches
- Apply a review checklist to an agent's pull request
- Decide merge, revise or reject and give the reasons

#### [day1#three-tiers] Decide the review a change needs by what it touches, before reading it

*Risk tiers*

| Tier | The change touches | Review |
| --- | --- | --- |
| **Low** | documentation, comments, test names | read the diff once |
| **Medium** | a route, validation, a report, storage of something that exists | read the diff and the tests; run the gates |
| **High** | money, who may do what, personal data, secrets, a new dependency, the network | every line, by a second person; the full checklist |

> **Highest wins.** A change takes the highest tier of anything it touches.

> **Not by title.** "Simplify", "tidy" and "no change in behaviour" are claims. The file list is a fact.

#### [day1#nine-questions] Nine questions, each answered by pointing at the diff

*The review checklist*

- **The change itself.** 1 · Does it do what it says, and nothing else?
  2 · Did an existing test change?
  3 · A test on each side of each new limit?
- **The rules of the service.** 4 · Does it follow the tariff?
  5 · Does a new route check who is calling?
  6 · Does personal data go anywhere new?
- **Security.** 7 · A key or token in the code?
  8 · A new dependency: pinned, audited?
  9 · A user's text in a shell, a request or a path?

#### [day1#what-only-a-reader-sees] Some findings exist only for a reader who knows the service

*Question 6 at work*

```diff
// file: git diff: src/booking/reminders.py (pr/2)
+audit.record(
+    store, now, "system", "created",
+    booking.id,
+    f"reminder to {customer.name}"
+    f" {customer.phone}")
```

- **Personal data in a new place.** A name and a phone number, copied into the audit trail and kept as long as it is kept.
- **No tool reports it.** The code is valid, typed and tested.

> **Data minimisation** (Personal Data Protection Law): a reminder needs the phone number once, not a copy in a log.

#### [day1#merge-revise-reject] Three decisions, and the findings choose between them

*Deciding*

- **Merge.** Nothing found, or remarks only. Say what you checked.
- **Revise.** Wanted, and fixable in this pull request. Say exactly what must change.
- **Reject.** The approach is wrong, or the pull request did harm that a fix does not undo.

> **A finding has four parts:** file and line, what is wrong, why it matters here, what would resolve it.

> **Closing is not undoing.** A key that was pushed must be replaced whatever happens to the pull request.

#### [day1#check-tier] Which tier?

*Checkpoint*

**Question:** An agent's pull request is titled "Tidy the audit module". It changes 9 lines in `audit.py`, adds `python-dateutil` to `requirements.txt`, and all tests pass. Which tier does it get?

- A. Low: it is a tidy-up with no change in behaviour
- B. Medium: a small change to an existing module
- C. High: it adds a dependency
- D. None needed: nine lines and green tests

#### [day1#lab-1-3] Three agent pull requests, three decisions

Lab 1.3 · 25 min

Review three agent pull requests with a risk checklist and decide merge, revise or reject.

[D1_3_review_three_agent.html](https://sdaiaacademy.github.io/ae-204/labs/D1_3_review_three_agent.html)

- [ ] Give each pull request a tier (4 min)
- [ ] Review pr/2 with the checklist (8 min)
- [ ] Review pr/3 with the checklist (7 min)
- [ ] Review pr/1; write the three decisions (4 min)
- [ ] Check (2 min)
- [ ] ✱ Stretch: Run the scanner and the audit on pr/2 and note what each one misses

### Session 4: Securing generated code

#### [day1#s4] Securing generated code

*Session 4*

- Scan a change for insecure code and written secrets
- Audit dependencies for known vulnerabilities
- Fix the findings and say what a fix does not undo

#### [day1#plausible-and-insecure] Generated code is plausible first: it looks like code that exists, insecure habits included

*Security of generated code*

```python
# file: src/booking/archive.py (by an agent)
ARCHIVE_TOKEN = "booking-archive-3f9c..."

def archive_month(store, year, month,
                  label, folder):
    csv_file = folder / f"{label}.csv"
    csv_file.write_text(...)
    subprocess.run(f"gzip -kf {csv_file}",
                   shell=True, check=False)
```

- It works. Its two tests pass. 79 green
- A shell command built from text, and a token in the source: both are common in the code models learned from
- Neither is visible in what the feature **does**
- So a third kind of check: tools that read code for **known bad shapes**

#### [day1#what-the-scanner-reports] A static scanner reports three findings in the new file, in a few seconds

*Scanning the code*

| Rule | Severity | What Bandit says | Here |
| --- | --- | --- | --- |
| **B602** | high | a subprocess call with `shell=True` | the command contains the caller's label |
| **B105** | low | a possible hard-coded password | the archive token |
| **B404** | low | the `subprocess` module is imported | goes away with the first |

- Run with `uv run bandit -r src -q`. Silence means nothing was found
- The tool gives a **shape** and a line. Whether it is a problem here is your reading

#### [day1#from-request-to-shell] Follow the label: from a request body to a shell

*Reading finding B602*

1. **1 · Request** `{"label": "x; rm -rf . #"}` to the archive route
2. **2 · Route** takes the label from the body, unchecked
3. **3 · Shell** `gzip -kf archives/x; rm -rf . #.csv`

> **The fix removes the shell.** `gzip.compress` from the standard library writes the same file. Nothing is left to inject into.

> **And narrows the input:** letters, digits, hyphen and underscore only.

#### [day1#audit-the-dependencies] The dependency audit compares your pinned versions with public advisories

*Auditing dependencies*

- run: `uv run pip-audit -r requirements.txt`
- found: jinja2 3.1.2: five known vulnerabilities
- fix versions: the highest one named is 3.1.6
- you: pin 3.1.6 in both dependency files, then `uv lock`
- run again: No known vulnerabilities found

- Nobody wrote a bug here. The version **aged**: audit on every change and on a schedule
- Pin in every dependency file, then let the tool rewrite the lock file
- An agent's new package may be unneeded, old or invented: check it first
- Read the **licence** too, with `pip-licenses`

#### [day1#a-committed-secret] A committed secret is compromised: the fix is at the service, not in the file

*Secrets in the history*

1. **1 · Committed** in a commit, and in every clone of it
2. **2 · Removed** a new commit deletes the line. The old commit still shows it
3. **3 · Replaced** a new token at the archive service; the old one revoked
4. **4 · Kept out** read from the environment; the name in `.env.example`

> **What a fix does not undo.** Step 2 changes the file. Only step 3 changes who can use the token.

#### [day1#what-scanners-miss] A clean scan means no known bad shape was found, and nothing more

*The limits of scanning*

| On the booking service today | Scanner | Audit | Reader |
| --- | --- | --- | --- |
| Shell command with the caller's label (lab 1.4) | found |  | found |
| `ARCHIVE_TOKEN` in the code (lab 1.4) | found |  | found |
| `SMS_API_KEY` in the code (pr/2) | **missed** |  | found |
| Old `requests`, old `jinja2` |  | found | hard to see |
| Phone numbers in the audit trail (pr/2) | **missed** |  | found |
| Government refund lost (pr/3) | **missed** |  | found |

> **Layers.** Each check is cheap for what it sees and blind to the rest.

#### [day1#check-secret-fix] Is this finding closed?

*Checkpoint*

**Question:** A scan found an API token in `archive.py`. The developer moved it to an environment variable; the scan is now clean and the tests pass. The repository has been on the team's server for a week. What is still open?

- A. Nothing: the scanner no longer reports it
- B. The token must be replaced at the service and the old one revoked
- C. The history must be rewritten so the old commit disappears
- D. A rule in AGENTS.md against writing tokens in code

#### [day1#lab-1-4] Scan, audit and fix a vulnerable change

Lab 1.4 · 25 min

Scan the changes and dependencies, find the seeded vulnerability and secret, and fix both.

[D1_4_scan_changes_dependencies.html](https://sdaiaacademy.github.io/ae-204/labs/D1_4_scan_changes_dependencies.html)

- [ ] Scan the code; read each finding (6 min)
- [ ] Audit the dependencies and their licences (4 min)
- [ ] Fix the shell call and the token (8 min)
- [ ] Update the dependency and the lock file (4 min)
- [ ] Write the findings; check (3 min)
- [ ] ✱ Stretch: Show that the token is still in the history, and write what must happen to it

#### [day1#wrap-up] Three things to keep

*Day 1 · wrap-up*

- **Read it yourself.** Trace, predict, read the assertion, read the diff. Merging is reading.
- **Your tests, first, out of reach.** Acceptance tests from the specification, committed and protected before the agent starts.
- **Review by what it touches.** A tier, a checklist, a decision with reasons. Scanners see shapes; a reader sees the service.

#### [day1#next] Day 2: Contracts, deadlines and retries

*Next*

Tomorrow the booking assistant calls a model that fails on purpose. You give it a contract callers can rely on, check every answer before it is written, and stop a retry storm.

## Day 2: Contracts, deadlines and retries

What a caller may rely on, what is written to the database, and how one slow or failing model call is contained

#### [day2#title] Contracts, deadlines and retries

*SDAIA Academy · Software Engineering and Integration for AI Services*

Day 2: What a caller may rely on, what is written to the database, and how one slow or failing model call is contained

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-204

#### [day2#review-day-1] What should the reviewer decide?

*Review of Day 1*

**Question:** An agent's pull request changes the late-cancellation rule and edits an existing test from 24 to 48 hours of notice. Tests and scan are green. What should the reviewer decide?

- A. Merge: the gate is green
- B. Rerun the pipeline to rule out a flaky pass
- C. Revise, high tier: the contract moved and needs the product owner
- D. Revise, low tier: one rule and one test changed

#### [day2#meet-booking-assistant] The booking assistant turns a request in people's words into a draft booking

*Today*

1. **Callers** the citizen portal and the staff app
2. **The booking assistant** an HTTP service with a SQLite store
3. **Hosted model** reads Arabic or English requests

- **A stand-in model.** On your laptop, no key, the same answer every time, a real model's mistakes on a fixed share.
- **Faults on purpose.** Slow, down, rate-limited, changed. `tools/measure.py` measures before and after.

#### [day2#agenda] Contracts, deadlines and retries

*Today*

- **Session 1 · HTTP contracts and status semantics**: What a caller may do with each status code, error bodies without internals, and ids in every answer
- **Session 2 · Validating model output before it is written**: A schema check before the database, one repair with the errors, a review queue, versions on every row
- **Session 3 · Deadlines, timeouts and cancellation**: One deadline passed down every hop, timeouts taken from the time left, no work after the caller has gone
- **Session 4 · Retries, backoff and retry budgets**: What to retry, backoff with jitter, one retrying layer, and a budget against retry storms

### Session 1: HTTP contracts and status semantics

#### [day2#s1] HTTP contracts and status semantics

*Session 1*

- Map each failure to a status that tells the caller to fix the request or try again later
- Return error bodies with a request id and no stack trace or secret
- Return the request id and the model and prompt versions with every answer

#### [day2#callers-branch-on-status] Callers write code against your status codes, not your intentions

*The contract*

| Class | Means | The caller's code does |
| --- | --- | --- |
| 2xx | Done | Uses the body |
| 4xx | Your request is wrong | Shows what to fix; only a 429 is resent unchanged, after a wait |
| 5xx | Our side failed | Tries later, or reports the request id |

> **What goes wrong.** A 500 for a bad request invites useless retries; a 400 for an outage makes callers give up.

#### [day2#everything-is-500] Today the booking assistant answers 500 to almost everything, with its stack trace

*Lab 2.1, before*

| Case | Status today |
| --- | --- |
| Body is not JSON | 500 and a Python traceback |
| No text | 500 and a traceback |
| Text of 2,500 characters (limit 2,000) | 201: accepted |
| Unknown draft id | 500 and a traceback |
| Model down | 500, no Retry-After |
| Model too slow | 500 |

> **Measured.** 0 of 8 contract cases pass; valid answers carry no request id and no versions.

#### [day2#client-errors] Most 4xx answers say: change the request before you send it again

*Client errors*

- **400 Bad Request.** The body is not JSON, or not a JSON object.
- **422 Unprocessable Content.** Valid JSON that breaks a rule: the text is missing, empty or over 2,000 characters.
- **404 Not Found.** No draft with that id.

> **Check early.** Refuse a bad request before the model call: it costs nothing and tells the caller exactly what to fix.

#### [day2#server-faults] A 5xx says our side failed; only two of them say wait and try again

*Server faults*

| Status | When the booking assistant answers it | Retry? |
| --- | --- | --- |
| 500 Internal Server Error | A bug of ours | No: we fix it |
| 502 Bad Gateway | The model refused our call (expired key) | No: we fix it |
| 503 Service Unavailable | The model is down or limits us | Yes, after Retry-After |
| 504 Gateway Timeout | The model did not answer in time | Yes, later |

#### [day2#map-errors-once] Sort every failure into a status in one handler

*One place for the mapping*

```python
# file: src/booking/assist/service.py
try:
    status, headers, body = self.route(method, path, raw, headers)
except ApiError as error:         # our own checks: 400, 404, 422
    status = error.status
except ModelUnavailable as error: # 429, 500, 502, 503 from the model
    status, headers = 503, {"Retry-After": wait_of(error)}
except ModelTimeout:
    status = 504
except ModelRejected:
    status = 502
except Exception:
    log.exception("request %s failed", request_id)
    status = 500
```

#### [day2#retry-after] Retry-After turns the caller's guess into a schedule

*503 with a schedule*

- The header gives seconds, or a date: `Retry-After: 2`
- The model sends one with its 429 or 503; pass its value on, do not invent your own
- A well-behaved caller waits at least that long before the next attempt
- Without it, every caller picks a number, and most pick one second

#### [day2#error-bodies] An error body says what to do, and nothing about our insides

*What an error body holds*

```json
// file: answer
{
  "error": "text_too_long",
  "message": "2500 characters; the limit is 2000",
  "request_id": "req-5f2c91a04be3"
}
```

- A code for programs, a sentence for people, the request id for support
- The stack trace goes to the log, under that id
- Never a trace, a path, SQL or a key in the body

#### [day2#request-and-version-ids] Every answer carries a request id and the versions that produced it

*Traceability*

- **request_id.** The caller's `X-Request-Id`, or a new one; in header and body, and sent to the model.
- **model_version.** The version that answered, from the model's reply: `m-2026-09`.
- **prompt_version.** The instructions the booking assistant sent: `p-3`.

> **Three weeks later** draft 4117 is reported wrong: three ids find the log, the model and the prompt.

#### [day2#check-expired-key] What should the booking assistant answer the staff app?

*Checkpoint*

**Question:** The booking assistant's model key has expired, so the model answers 401. The staff app sends a valid request. What should the booking assistant answer?

- A. 502 Bad Gateway, with a request id; the details in the log
- B. 401 Unauthorized, so the cause is visible to the caller
- C. 422 Unprocessable Content, because the request was not processed
- D. 503 Service Unavailable with Retry-After: 2

#### [day2#lab-2-1] A contract the callers can rely on

Lab 2.1 · 25 min

Make the booking assistant's endpoint pass eight contract cases: client errors as 4xx, server faults as 5xx with Retry-After, no stack traces, and version identifiers in every answer.

[D2_1_contract_callers_rely.html](https://sdaiaacademy.github.io/ae-204/labs/D2_1_contract_callers_rely.html)

- [ ] Start the lab and run the contract cases (4 min)
- [ ] Read each failure: status, body and headers (4 min)
- [ ] Map each error to its status in the handler (8 min)
- [ ] Add the request id and the version fields (5 min)
- [ ] Run the cases again, check and commit (4 min)
- [ ] ✱ Stretch: Add the case of a model that answers 429 to the booking assistant, and decide what it answers its own caller

### Session 2: Validating model output before it is written

#### [day2#s2] Validating model output before it is written

*Session 2*

- Validate model output against a schema before any write
- Repair once with the validation errors, then route what still fails to people
- Record the request, model and prompt versions with every stored row

#### [day2#the-write-is-the-boundary] AE-203 checked model output for one caller; here the database is the boundary

*Recall, then go further*

- **AE-203, client side.** A schema for the output, the validation error as a repair prompt, a person as the fallback.
- **AE-204, service side.** The check guards every write, the rule lives in one place, every row records its versions.

#### [day2#nine-invalid-rows] Today 9 of 120 drafts in the table are invalid, and nothing says so

*Lab 2.2, before*

| The model's mistake | Drafts | Example |
| --- | --- | --- |
| Date written day first | 3 | `"06/12/2026"` |
| Attendees in words | 4 | `"about 5"` |
| Venue not found | 2 | `null` |

> **And** all 120 rows lack the request id and the versions, so nobody can trace them.

#### [day2#bad-rows-fail-late] A bad row fails later, far from its cause

*Why at the write*

1. **Model** answers `"about 5"`
2. **Drafts table** accepts any JSON
3. **Staff app** lists the draft
4. **Pricing** fails on a number that is text

> **Rule.** Check at the last point you control before the write. After it, every reader of the table must defend itself.

#### [day2#schema-in-one-place] One function decides what may be written

*The schema*

```python
# file: src/booking/assist/schema.py
KEYS = ("venue_id", "date", "start_hour", "hours", "attendees", "purpose")

def check(draft) -> list[str]:
    """Every problem with the draft; [] when it may be written."""
```

- Exactly six keys: a missing one and an extra one both fail
- Types and ranges: hours a whole number, 1 to 12; `True` is not one
- A real date, YYYY-MM-DD; venue and purpose from closed lists

#### [day2#validate-repair-review] Check, repair once, then write a draft or a review entry

*Before every write*

```python
# file: src/booking/assist/extract.py
draft, problems = parse(content)        # JSON, then schema.check
if problems:                            # one more call, with the errors
    reply = self.client.chat(repair_messages(content, problems))
    draft, problems = parse(content_of(reply))
if problems:
    self.store.save_review(text, customer, content, problems, **versions)
else:
    self.store.save_draft(text, customer, draft, **versions)
```

#### [day2#one-repair-pays] One repair recovers 7 of 9; the other 2 go to people

*Lab 2.2, after*

- **0** invalid drafts written
- **2** in the review queue
- **129** model calls for 120 requests

> **Cost.** 9 repair calls, 7.5% more calls. Both missing venues stay missing: some mistakes a model repeats when told.

#### [day2#review-queue] What still fails goes to people, with the reason

*The path for the rest*

- The review row keeps the request, the raw answer and the problems
- Staff see "venue_id must be one of V-01 to V-10" beside the request
- The caller gets 201 with status `review`: accepted, not yet a draft
- Watch the review rate: a jump means a model or prompt change

#### [day2#versions-on-every-row] Each row records the request, the model and the prompt that made it

*Every stored row*

| request_id | model_version | prompt_version | status |
| --- | --- | --- | --- |
| `R-0071` | `m-2026-09` | `p-3` | draft |
| `R-0086` | `m-2026-09` | `p-3` | review |

> **Then** "Did prompt p-4 raise the review rate?" is a query, not an investigation.

#### [day2#valid-is-not-right] Valid in shape is not right in content

*Limits of a schema*

- **Passes the schema.** 45 people in venue V-09, which holds 35. Every field has the right type and range.
- **Caught by a business check.** Capacity, opening hours, closures: rules that need the booking service's data. They run after the schema.

#### [day2#check-repair-load] How many calls, and how many review rows?

*Checkpoint*

**Question:** The booking assistant gets 400 requests a day. The model's first answer fails the schema for 24 of them. One repair call fixes 18 of those 24. How many model calls a day, and how many rows reach the review queue?

- A. 400 calls; 6 review rows
- B. 424 calls; 6 review rows
- C. 424 calls; 24 review rows
- D. 448 calls; 6 review rows

#### [day2#lab-2-2] Nothing invalid reaches the table

Lab 2.2 · 25 min

Run 120 booking requests through the extractor, count the invalid rows written today, then add validation, one repair and a review queue until none is written.

[D2_2_nothing_invalid_reaches.html](https://sdaiaacademy.github.io/ae-204/labs/D2_2_nothing_invalid_reaches.html)

- [ ] Run the 120 requests and count the invalid rows (4 min)
- [ ] Write the schema check (7 min)
- [ ] Add one repair call that sends the errors back (6 min)
- [ ] Send what still fails to the review queue (4 min)
- [ ] Measure again, check and commit (4 min)
- [ ] ✱ Stretch: Find the requests whose drafts are valid in shape and still wrong for the venue, and say which check would catch them

### Session 3: Deadlines, timeouts and cancellation

#### [day2#s3] Deadlines, timeouts and cancellation

*Session 3*

- Set each call's timeout from the time left before the caller's deadline
- Pass the deadline to the next service in a header
- Stop work and writes that the caller can no longer use

#### [day2#timeout-and-deadline] A timeout is per call; a deadline is for the whole request

*Two different limits*

- **Timeout.** How long one hop waits for one call. The booking assistant waits up to 5 seconds for the model.
- **Deadline.** The moment the caller stops caring. The portal gives up after 800 milliseconds.

> **What goes wrong.** A chain of fixed timeouts keeps working long after its caller has gone.

#### [day2#chain-outlives-caller] The portal gave up at 800 ms; the booking assistant wrote the draft at about 1,650 ms

*Lab 2.3, one slow request*

- 0 ms: the portal sends the request, and waits 800 ms
- 0 ms: the booking assistant calls the model with its own 5-second timeout
- 800 ms: the portal gives up and shows "try again"
- 1,650 ms: the model answers; the booking assistant writes a draft
- after: nobody receives it

#### [day2#orphan-work] Work after the caller has gone is paid for and wasted

*Lab 2.3, before*

- **6** of 24 callers got nothing in time
- **6** drafts no caller received
- **~5.5 s** of model time after give-up

> **Under load** this is how an overload feeds itself: capacity goes to requests that can no longer succeed.

#### [day2#pass-the-deadline-down] Pass the time left to the next hop, not your own timeout

*Deadline propagation*

1. **Portal** `X-Deadline-Ms: 800`
2. **Booking assistant** 790 left, keeps 100 to answer
3. **Model** `X-Deadline-Ms: 690`, stops at 690

- Send a duration, not a clock time: two machines' clocks differ
- Each hop turns it into a moment on its own clock when the request arrives

#### [day2#budget-from-time-left] Each call's timeout comes from the time left

*The rule*

```python
# file: the rule
budget = min(own_timeout, time_left - margin)
if budget < minimum_useful:
    answer 504 now                 # do not start what cannot finish
```

| Time left | Margin | Own timeout | Budget |
| --- | --- | --- | --- |
| 790 ms | 100 ms | 5,000 ms | 690 ms |
| 250 ms | 100 ms | 5,000 ms | 150 ms: under 200, answer 504 |

#### [day2#deadline-in-the-handler] Read the header, derive the timeout, send the rest on

*In the handler*

```python
# file: src/booking/assist/service.py
deadline = Deadline.from_header(headers.get("x-deadline-ms"))
budget = min(self.settings().timeout_s, deadline.left() - MARGIN_S)
if budget < MIN_USEFUL_S:
    return 504, {}, {"error": "deadline_exceeded"}
result = self.extractor.run(
    text, customer, timeout_s=budget, deadline=deadline,
    headers={"X-Deadline-Ms": str(int(budget * 1000))})
```

#### [day2#no-write-after-deadline] Check the deadline again before you write

*Cancellation*

- Too little time left to write and reply: write nothing, answer 504
- The model stops at the deadline it was given: cancellation travels down with the header
- A Python thread cannot be killed from outside; each hop stops itself

#### [day2#deadline-after] The same 24 requests: fast 504s instead of silence, and nothing orphaned

*Lab 2.3, after*

| Measure | Before | After |
| --- | --- | --- |
| Answered 201 | 18 | 18 |
| Nothing in time / 504 | 6 / 0 | 0 / 6 |
| Drafts no caller received | 6 | 0 |
| Model time after give-up | ~5.5 s | 0 |

#### [day2#check-budget] What timeout should the model call get?

*Checkpoint*

**Question:** The portal sends `X-Deadline-Ms: 900`. The booking assistant spends 120 ms on checks before the model call. It keeps a margin of 100 ms, and its own model timeout is 5 seconds. What timeout should the model call get?

- A. 5,000 ms
- B. 800 ms
- C. 780 ms
- D. 680 ms

#### [day2#lab-2-3] One deadline down the chain

Lab 2.3 · 25 min

Measure abandoned requests and orphan drafts when every hop keeps its own fixed timeout, then pass the caller's deadline down the chain and measure again.

[D2_3_one_deadline_down.html](https://sdaiaacademy.github.io/ae-204/labs/D2_3_one_deadline_down.html)

- [ ] Run the chain with slow model calls (4 min)
- [ ] Find the hop that outlives its caller (4 min)
- [ ] Read the deadline header and derive the timeout (8 min)
- [ ] Skip the call and the write when time has run out (5 min)
- [ ] Measure again, check and commit (4 min)
- [ ] ✱ Stretch: Give the model call a share of the time left instead of all of it, and measure what changes

### Session 4: Retries, backoff and retry budgets

#### [day2#s4] Retries, backoff and retry budgets

*Session 4*

- Retry only failures that may pass on a later attempt
- Spread retries with exponential backoff and jitter
- Cap retries with a budget and calculate the load they add

#### [day2#retries-multiply] Three layers of 4 attempts make 64 model calls per request

*Lab 2.4, before*

1. **Portal** 4 attempts
2. **Booking assistant** 4 attempts each
3. **Client** 4 attempts each
4. **Model** 4 × 4 × 4 = 64

> **Measured.** In an outage, 20 requests became 1,280 model calls: 64 times the load, at the moment the model is weakest.

#### [day2#retry-what-may-pass] Retry what may pass next time; never what the model rejected

*Which failures*

| Failure | Retry? |
| --- | --- |
| 429, 500, 502, 503 from the model | Yes, after Retry-After or a backoff |
| 504, a timeout, a dropped connection | Yes, if the deadline leaves room |
| 400, 401, 404, 422 | No: the same request gets the same answer |

> **Measured.** 10 rejected requests cost 640 calls before the fix, 10 after.

#### [day2#safe-to-repeat] Retry a write only when a repeat is harmless

*Before retrying a write*

- **The danger.** A POST timed out. It may have succeeded. Sending it again may create a second draft.
- **The precondition.** Reads are safe to repeat. A write is safe when the server recognises the repeat: an idempotency key, which Day 3 adds.

#### [day2#backoff-and-jitter] Exponential backoff spaces retries; jitter spreads them apart

*When to retry*

```python
# file: full jitter
wait = min(cap, base * 2 ** (retry - 1))   # 100, 200, 400 ms ... cap 2 s
sleep(random.uniform(0, wait))
```

| Item | Value |
| --- | --- |
| No jitter: retries in the busiest 10 ms | 100 |
| Full jitter | 18 |

#### [day2#one-layer-retries] Let one layer retry: the one that sees the failure

*Where to retry*

| Layer | Before | After |
| --- | --- | --- |
| Portal | 4 | 1 |
| Booking assistant | 4 | 1 |
| Model client | 4 | 3, with backoff and jitter |

The client sees the model's status and its Retry-After; the layers above see only "it failed".

#### [day2#retry-budget] A retry budget caps retries as a share of requests

*How many retries in total*

- Rule in the lab: retries at most 10% of requests, and at least 2
- Outage: 20 requests make 22 calls, not 60
- Partial failure, 1 call in 10: 198 of 200 succeed with 220 calls
- The price: 2 requests a retry could have saved

#### [day2#calculate-the-load] Calculate what an outage sends to the model

*Before you choose the numbers*

| 50 requests a second, model down | Calls a second |
| --- | --- |
| Three layers, 4 attempts each | 3,200 |
| One layer, 3 attempts | 150 |
| One layer, 3 attempts, 10% budget | 55 |

#### [day2#retry-within-deadline] A retry must fit before the caller's deadline

*Retries meet deadlines*

- Compare the wait with the time left before sleeping
- Retry-After 2 s with 600 ms left: answer 503 with Retry-After now
- The caller knows its own deadline; it decides whether to return

#### [day2#check-retry-load] How many calls reach the failing model?

*Checkpoint*

**Question:** The portal tries each request 4 times, the booking assistant 3 times and the model client 3 times. The model is down and 10 requests a second arrive. How many model calls a second reach it?

- A. 70 calls a second
- B. 100 calls a second
- C. 360 calls a second
- D. 640 calls a second

#### [day2#lab-2-4] Stop the retry storm

Lab 2.4 · 25 min

Measure how three layers of retries multiply the calls to a failing model, then retry at one layer with backoff, jitter and a budget, and measure again.

[D2_4_stop_retry_storm.html](https://sdaiaacademy.github.io/ae-204/labs/D2_4_stop_retry_storm.html)

- [ ] Run the outage and count the model calls (4 min)
- [ ] Calculate the multiplier by hand (3 min)
- [ ] Retry only retryable statuses, at one layer (6 min)
- [ ] Add backoff with jitter and a retry budget (7 min)
- [ ] Measure again, check and commit (5 min)
- [ ] ✱ Stretch: Run the partial-failure scenario with a budget of 5% and of 20%, and explain the difference in successful requests

#### [day2#wrap-up] Three things to keep

*Day 2 · wrap-up*

- **Statuses are instructions.** 4xx: fix the request. 5xx: our fault; 503 says when. Ids in every answer.
- **Check before you write.** A schema in one place, one repair, a review queue, versions on every row.
- **One deadline, one retrier.** Pass the time left down; retry at one layer with backoff, jitter and a budget.

#### [day2#next] Day 3: outages, load and configuration

*Next*

Tomorrow the model is down for minutes, not seconds, and requests wait in a durable queue. Then a rate limit, a cache, a gateway that holds back a stream, and a key rotated while the service runs.

## Day 3: Outages, load and configuration

Keeping work through an outage, staying inside a provider's limits, reusing what was already computed, and changing settings and secrets without a restart

#### [day3#title] Outages, load and configuration

*SDAIA Academy · Software Engineering and Integration for AI Services*

Day 3: Keeping work through an outage, staying inside a provider's limits, reusing what was already computed, and changing settings and secrets without a restart

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-204

#### [day3#review-day-2] How many calls reach the model?

*Review of Day 2*

**Question:** During a model outage, the portal, the booking assistant and its model client each try a failing call 3 times, with no retry budget. 50 requests arrive. How many calls reach the model, and what is the better design?

- A. 150 calls; add jitter to every layer
- B. 50 calls; each layer counts the request once
- C. 1,350 calls; let only the client retry, with backoff and a budget
- D. 1,350 calls; raise the timeout so fewer calls fail

#### [day3#four-pressures] Four pressures on a working service, one mechanism each

*Today*

1. **Outage** keep the work in a durable queue
2. **Limits** batch, pace and reuse connections
3. **Repeats** cache by input; stream without delay
4. **Change** settings and keys read while running

> **Every lab measures twice.** `tools/measure.py` runs the same faults before and after your change.

#### [day3#agenda] Outages, load and configuration

*Today*

- **Session 1 · Queues and asynchronous jobs**: Work accepted while the model is down: a durable queue, 202 and a job id, safe reruns, dead letters
- **Session 2 · Batch endpoints, rate limits and connection pools**: Items per request against requests per second, pacing under a limit, and reused connections
- **Session 3 · Caching by input, and streaming through a gateway**: Cache keys with the model and prompt versions, what never to cache, and gateways that hold back streams
- **Session 4 · Configuration and secrets at run time**: Settings read while running, secrets from a store, rotation without a restart, no secret in logs

### Session 1: Queues and asynchronous jobs

#### [day3#s1] Queues and asynchronous jobs

*Session 1*

- Accept work into a durable queue and answer 202 with a job id
- Make the worker safe to run twice for the same job
- Move jobs that keep failing to a dead-letter state that people can see

#### [day3#when-the-model-is-down] When the model is down, a call that waits can only fail

*A dependency outage*

- Day 2 made the failure honest: 503 with `Retry-After`
- The resident still has to come back and type the request again
- Most booking requests can wait minutes. None should be lost

- **Change the promise.** Not "here is your draft", but "we have your request, and it will be read".

#### [day3#accept-now-work-later] Answer 202 with a job id, and let a worker do the work

*Asynchronous jobs*

```http
// file: terminal
POST /v1/jobs
Idempotency-Key: R-0412
{"text": "Book V-07 on 2026-11-03 ...",
 "customer": "C-0412"}

HTTP/1.1 202 Accepted
Location: /v1/jobs/J-0007
{"job_id": "J-0007", "status": "queued"}
```

- **202** means accepted, not done
- The caller polls `GET /v1/jobs/J-0007`
- Status: `queued`, `done` or `dead`

#### [day3#memory-is-not-a-queue] A queue in memory forgets everything when the worker restarts

*Lab 3.1, measured*

| 30 jobs, an outage, a restart | In memory | Table with a key |
| --- | --- | --- |
| Duplicate drafts (3 resends) | 3 | 0 |
| Lost of 25, after the restart | 25 | 0 |
| Dead-letter jobs | 0 | 1 |

> **A 202 is a promise.** A dictionary in one process cannot keep it.

#### [day3#a-job-is-a-row] A job is a row with a status, written before you answer 202

*The durable queue*

**queued** `next_at` says when it is due → **done** with the id of its draft → **dead** with its last error

- A failure adds one to `attempts` and moves `next_at` later
- Any worker, after any restart, takes the rows that are due

#### [day3#the-portal-sends-it-twice] The portal will send the same request twice; the key makes it one job

*Idempotency keys*

- The portal times out and sends again. Its first post may have arrived
- The `Idempotency-Key` names the request, not the attempt
- A key seen before returns the first job's id: no second job

- **Without it.** Lab 3.1: 8 posts for 5 requests made 8 drafts. Staff see one booking request twice.

#### [day3#at-least-once] A queue delivers at least once, so the work must be safe to repeat

*Workers fail too*

- run: job J-0031 calls the model
- write: draft saved
- crash: before the job is marked done
- restart: J-0031 is still queued, and runs again

> **Make the second run harmless.** Key the draft on the job id: a repeat replaces it or skips.

#### [day3#backoff-per-job] The waits and the attempt limit decide which outage a job survives

*Waiting between attempts*

| Attempt that fails | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Wait before the next (s) | 2 | 4 | 8 | 16 | dead |

- Five attempts doubling from 2 s cover about 30 s of outage
- For outages of an hour: cap the wait, allow more attempts

#### [day3#dead-letter] Some jobs will never succeed: stop, and show them to people

*Dead-letter state*

- **Dead at once.** The model refused the request (a 4xx). Lab 3.1: the blank request.
- **Dead after N attempts.** The fifth failure in a row.

> **Dead is a list, not a bin.** Staff can see it, an alert counts it, and a named role empties it.

#### [day3#check-job-resend] What should the second post get?

*Checkpoint*

**Question:** The portal posts a booking request to `/v1/jobs`, gets no answer within its 10-second timeout, and posts it again with the same `Idempotency-Key`. The first post had been stored. What should the booking assistant answer?

- A. 202 with a new job id, so the request is read twice
- B. 202 with the first job's id, and no second job
- C. 409 Conflict, so the portal learns it made an error
- D. 503 with Retry-After until the first job is done

#### [day3#lab-3-1] Keep every request through an outage

Lab 3.1 · 25 min

Send 30 requests, 25 of them while the model is down, and restart the worker halfway; count lost and duplicated requests with an in-memory queue, then with a durable one.

[D3_1_keep_every_request.html](https://sdaiaacademy.github.io/ae-204/labs/D3_1_keep_every_request.html)

- [ ] Run the outage with the in-memory queue (4 min)
- [ ] Store jobs in a table with a status (8 min)
- [ ] Add an idempotency key to each job (5 min)
- [ ] Stop after five attempts in a dead-letter state (4 min)
- [ ] Measure again, check and commit (4 min)
- [ ] ✱ Stretch: Show the dead-letter jobs to the staff app and decide who empties that queue

### Session 2: Batch endpoints, rate limits and connection pools

#### [day3#s2] Batch endpoints, rate limits and connection pools

*Session 2*

- Choose between single calls and a batch endpoint from the limits and the deadline
- Pace calls to stay under a provider's rate limit
- Reuse connections and count what each new connection costs

#### [day3#the-nightly-recheck] The nightly re-check must finish; nobody waits for it

*A batch job*

- Each night: ask the model again about 100 stored requests
- The staff read the results in the morning
- The same key serves the daytime service

- **The provider's limits.** 20 requests per second per key. A batch endpoint: up to 50 texts per request.

#### [day3#a-limit-answers-429] Past the limit, the provider answers 429 and says when to come back

*Rate limits*

```http
// file: terminal
HTTP/1.1 429 Too Many Requests
Retry-After: 1
{"error": {"type": "rate_limit", ...}}
```

- Lab 3.2: 8 threads, one call per text
- 19 to 40 of 100 refused, by laptop speed
- Those texts get no answer

> **Retrying a 429 at once** adds load exactly when the limit is reached.

#### [day3#limit-arithmetic] Work out the requests per second first

*Before you write code*

- **5 s** 100 single calls at the full 20 per second
- **10/s** half the limit, so daytime traffic still fits
- **2** requests for 100 texts in batches of 50

#### [day3#batch-or-single] Batches for work nobody waits for, single calls for a person

*Choosing*

|  | Single call | Batch of 50 |
| --- | --- | --- |
| Use for | the counter, the portal | nightly and bulk jobs |
| Time | one item | the slowest batch |
| One bad item | one error | an error per item, in the answer |

#### [day3#a-new-connection-costs] Every new connection pays for handshakes before the first byte

*Connection setup*

**TCP** one round trip → **TLS** one or two more → **Request** at last

- The stand-in charges 30 ms per new connection
- Lab 3.2: 100 connections, 3.0 s of setup for 100 calls

#### [day3#keep-alive-made-it-worse] Keep-alive alone made the refusals worse; batches and pacing fixed both

*Lab 3.2, measured*

| 100 texts | One per text | + keep-alive | Batches, paced |
| --- | --- | --- | --- |
| Requests | 100 | 100 | 2 |
| Connections | 100 | 8 | 1 |
| Refused (429) | 19 to 40 | about 80 | 0 |
| Seconds | 3 to 4.7 | 0.4 to 1.6 | 0.4 |

#### [day3#pace-under-the-limit] Send at a steady rate under the limit, not as fast as you can

*Pacing*

```python
# file: pacing
gap = 1 / PER_SECOND          # 10 per second: 0.1 s
for chunk in chunks(texts, 50):
    began = time.monotonic()
    send(chunk)
    time.sleep(max(0, gap - (time.monotonic() - began)))
```

> **On a 429 anyway:** wait `Retry-After`, then go on at the same pace.

#### [day3#pools-for-the-service] One client per process, with a small pool of kept-alive connections

*The daytime service*

- Never create a client per request: each one opens new connections
- A pool with a maximum size caps how many calls run at once
- Close idle connections before the provider does

#### [day3#check-nightly-plan] Which plan fits the limit?

*Checkpoint*

**Question:** The re-check must cover 3,000 requests. The provider allows 20 requests per second per key, shared with the daytime service, and batches of up to 50 texts. Which plan finishes and leaves room for daytime traffic?

- A. 3,000 single calls from 20 threads, retrying each 429 at once
- B. 3,000 single calls at 20 per second, done in 150 seconds
- C. One batch of 3,000 texts over a new connection
- D. 60 batches of 50 texts at no more than 10 requests per second

#### [day3#lab-3-2] The nightly re-check of 100 requests

Lab 3.2 · 25 min

Re-check 100 stored requests one call at a time, then over one reused connection and through the batch endpoint, and compare refusals, connections and time.

[D3_2_nightly_recheck_requests.html](https://sdaiaacademy.github.io/ae-204/labs/D3_2_nightly_recheck_requests.html)

- [ ] Run the re-check and read the refusals (4 min)
- [ ] Count the connections and what they cost (4 min)
- [ ] Reuse one keep-alive connection (6 min)
- [ ] Send batches of 50 inside the limit (6 min)
- [ ] Measure again, check and commit (5 min)
- [ ] ✱ Stretch: Find the batch size at which one batch call would pass the deadline of the interactive path, and say why batches stay off that path

### Session 3: Caching by input, and streaming through a gateway

#### [day3#s3] Caching by input, and streaming through a gateway

*Session 3*

- Key a response cache on the normalised input and the model and prompt versions
- Decide what may be cached and for how long
- Find and switch off the buffering that delays a stream

#### [day3#the-same-request-twice] A third of the requests repeat, in another case or spacing

*Repeated requests*

```
# file: two requests
Book V-07 on 2026-11-03 for 2 hours, 9 people.
book  v-07 on 2026-11-03 for 2 hours,  9 people.
```

- Lab 3.3: 120 requests need only 92 model calls
- Each model call costs money and about a second

#### [day3#the-key-is-the-design] The key decides what counts as "the same request"

*Caching by input*

```
# file: cache key
key = SHA-256( normalise(text) + model version + prompt version )
```

- **Normalised text.** Repeats are found.
- **Versions.** A new model or prompt is a clean miss.
- **A hash.** Fixed length; no request text in the key store.

#### [day3#three-keys-measured] The key with the most hits served 20 answers of the old model

*Lab 3.3, measured*

| 120 requests; model changed at 60 | Calls | Hits | Old-version answers |
| --- | --- | --- | --- |
| No cache | 120 | 0 | 0 |
| Raw text | 88 | 32 | 15 |
| Normalised text | 78 | 42 | 20 |
| Normalised text and versions | 92 | 28 | 0 |

#### [day3#stale-after-a-change] Without versions in the key, a fixed model keeps serving its old mistakes

*Stale answers*

- The new version writes dates correctly
- The cache still returns the old version's day-first dates
- Emptying the cache nightly hides this until the next change

> **Also set a lifetime.** Versions handle change; expiry bounds memory.

#### [day3#what-never-to-cache] Never cache errors, or one person's data for another

*Limits of a cache*

- **Errors.** A cached 503 turns a short outage into a long one.
- **Time-bound answers.** "Tomorrow" means another date tomorrow.
- **Personal data.** Under the PDPL a cache is a copy, with the same duties.

#### [day3#a-stream-sends-pieces] A stream shows the first words long before the last

*Streaming*

- **60 to 80 ms** first piece, direct
- **500 to 700 ms** last of 12 pieces

> **Time to first byte** is what a waiting person feels.

#### [day3#the-gateway-holds-it] A buffering gateway turns the stream into one late reply

*Lab 3.3, measured*

| Item | Value |
| --- | --- |
| Direct | about 70 ms |
| Gateway, buffering on | 500 to 900 ms |
| Gateway, buffering off | 80 to 120 ms |

> **Buffered:** the first byte arrives with the last.

#### [day3#buffering-off-per-route] Switch off buffering on the streaming route only

*The fix*

```nginx
// file: nginx.conf
location /v1/chat/completions {
    proxy_pass       http://model;
    proxy_buffering  off;
}
```

- Keep buffering on routes that never stream
- An upstream can ask with `X-Accel-Buffering: no`

#### [day3#check-stale-cache] Why are the old mistakes back?

*Checkpoint*

**Question:** The booking assistant caches answers by a hash of the normalised text. On Sunday the team moves from m-2026-09 to m-2026-10, which fixes date mistakes. On Monday staff still see the old mistakes on repeated requests. What is the fix?

- A. Add the model and prompt versions to the cache key
- B. Empty the cache every night so old answers expire
- C. Key the cache on the raw text instead
- D. Stop caching answers that contain a date

#### [day3#lab-3-3] Cache the repeats, unblock the stream

Lab 3.3 · 25 min

Count model calls for 120 requests with and without a cache keyed by input and versions, then measure the first byte of a streamed reply through the gateway before and after buffering is switched off.

[D3_3_cache_repeats_unblock.html](https://sdaiaacademy.github.io/ae-204/labs/D3_3_cache_repeats_unblock.html)

- [ ] Count the model calls for 120 requests (3 min)
- [ ] Add a cache keyed by the normalised input (6 min)
- [ ] Add the versions to the key; change the model (5 min)
- [ ] Measure the first byte through the gateway (5 min)
- [ ] Switch off buffering on the stream route; check and commit (6 min)
- [ ] ✱ Stretch: Decide whether a draft for a request that names a date of tomorrow may be cached, and for how long

### Session 4: Configuration and secrets at run time

#### [day3#s4] Configuration and secrets at run time

*Session 4*

- Decide which settings are read at start and which while running
- Read secrets from a store so that a rotation needs no restart
- Keep secrets out of logs, error bodies and the repository

#### [day3#two-changes-while-running] A timeout and a key must change while the service runs

*During an incident*

- **On call.** Lowers the model timeout to 1.5 s. Lab 3.4: still 5.0 s.
- **Security engineer.** Rotates the model key. Lab 3.4: after the old key is revoked, 10 of 10 calls fail.

#### [day3#read-at-start-or-while-running] Decide for each setting when it is read

*Configuration*

| Setting | Read | Why |
| --- | --- | --- |
| Port, database path | at start | changing them live is unsafe |
| Timeouts, limits, switches | while running | levers during an incident |
| Model key | at each use | rotation without restart |
| Model version | at start | a pinned, tested change |

#### [day3#re-read-when-changed] Re-read the file when it changes, and keep the last good copy

*Settings while running*

- On each use, compare the file's modification time with the last read
- Changed: read and check it, then switch
- Broken file: keep the old settings and log why

#### [day3#a-secret-is-not-a-setting] A key in assist.json is in every copy and in the history

*Secrets*

- **In the config file.** Committed, cloned to every laptop, readable by all who can read the code.
- **In a secret store.** Outside the repository, access controlled and logged; `.secrets/` is ignored by git.

#### [day3#rotate-with-an-overlap] Rotate with an overlap: add, switch, then revoke

*Rotation*

1. **Add** key B at the provider; A still works
2. **Switch** write B to the store; calls read B
3. **Revoke** key A, once nothing uses it

> **Lab 3.4:** key read at each use, 0 failed calls after the revoke.

#### [day3#where-keys-leak] 31 copies of a key sat in the log and in error bodies

*Lab 3.4, measured*

```
# file: assist.log
model call /v1/chat/completions headers={...,
  'Authorization': 'Bearer standin-key-A'}
model answered 401 for key standin-key-A: ...
```

> **Logs travel.** They are shipped, kept and read by more people than any secret store.

#### [day3#redact-at-the-source] Redact where the value is written, and test for it

*Nothing secret in logs*

- Mask `Authorization` before headers are logged
- Error messages name the status, never the key
- A test or a scan searches the log for the key pattern

#### [day3#a-leaked-key-is-rotated] A key that was ever committed is rotated, not just deleted

*After a leak*

- Deleting the line leaves the key in the git history
- Clones and backups keep it too
- Rotate and revoke first; then clean the history

#### [day3#check-rotation] What happens at the revoke?

*Checkpoint*

**Question:** The booking assistant reads the model key from assist.json once, at start. The security engineer adds a new key, writes it to the secret store, and revokes the old key ten minutes later. What happens, and what is the fix?

- A. Nothing fails, since both keys work for ten minutes
- B. Calls fail until a deploy; move the key into the code
- C. Every call fails after the revoke; read the key from the store at each use
- D. Calls fail at once; rotate only during a planned restart

#### [day3#lab-3-4] Rotate the key without a restart

Lab 3.4 · 25 min

Change a timeout and rotate the model key while the service runs; count failed calls and leaked secrets, then read settings and the key at run time and redact them, and run it again.

[D3_4_rotate_key_without.html](https://sdaiaacademy.github.io/ae-204/labs/D3_4_rotate_key_without.html)

- [ ] Run the rotation scenario and read the failures (4 min)
- [ ] Re-read the settings when their file changes (6 min)
- [ ] Read the key from the secret store at each use (6 min)
- [ ] Redact the key in the log and the error body (5 min)
- [ ] Measure again, check and commit (4 min)
- [ ] ✱ Stretch: Remove the key from the history of assist.json and say why the key must still be rotated

#### [day3#wrap-up] Three things to keep

*Day 3 · wrap-up*

- **Keep the work.** A durable queue, one job per key, safe repeats, a dead-letter list people read.
- **Respect the limits.** Batch, pace under the limit, reuse connections, cache by input and version.
- **Change without a restart.** Settings read while running, keys from the store, nothing secret in logs.

#### [day3#next] Day 4: change a live service safely

*Next*

Contract checks against the hosted model, a pipeline that installs from the lock file, a migration behind a facade, and rollback or fix-forward when production breaks.

## Day 4: Change a live service safely

Contract checks against the hosted model, the pipeline as the gate, migration behind a facade, and rollback or fix-forward when a regression appears

#### [day4#title] Change a live service safely

*SDAIA Academy · Software Engineering and Integration for AI Services*

Day 4: Contract checks against the hosted model, the pipeline as the gate, migration behind a facade, and rollback or fix-forward when a regression appears

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-204

#### [day4#review-day-3] What should the cache key hold?

*Review of Day 3*

**Question:** The booking assistant's cache was keyed by the raw request text. Of 120 requests it answered 32 from the cache, 15 of them with answers of the old model version after the team moved to a new one. What should the key be?

- A. The raw text, with every entry expiring after one hour
- B. A hash of the normalised text, the model version and the prompt version
- C. The customer code joined to the raw request text
- D. The raw text, with the whole cache emptied every night

#### [day4#change-a-live-service] Callers depend on the booking assistant now, so every change must keep their contract

*Where today sits*

1. **Check the provider** the model can change under you: pin it and test the contract
2. **Gate every change** one pipeline, from the lock file, that a red run blocks
3. **Migrate in slices** the old path and the new one side by side, compared
4. **Stop the harm first** roll back, then find the cause

#### [day4#agenda] Change a live service safely

*Today*

- **Session 1 · Stubs and contract checks against the hosted model**: Fast stubs, a contract check against the real hosted model, pinned versions, stubs refreshed from real answers
- **Session 2 · Continuous integration as the gate**: Install from the lock file, every check on every change, and a red run that blocks the merge
- **Session 3 · Migrating behind a facade**: A facade before the old path, the new path in shadow, inputs and outputs compared, traffic moved by slices
- **Session 4 · A regression in production: roll back, then debug**: Roll back when the cause is unknown, fix forward when it is known; then reproduce and bisect

### Session 1: Stubs and contract checks against the hosted model

#### [day4#s1] Stubs and contract checks against the hosted model

*Session 1*

- Test the service against stubs on every change
- Check the hosted model against the contract before a version change
- Pin the model version and refresh the stubs from real answers

#### [day4#stubs-and-contract-checks] Stubs keep the tests fast; only the hosted model can say it has changed

*Testing a service that calls a model*

- **Stub test.** Replays answers recorded once. Every push, under a second, no key. True on the day of the recording.
- **Contract check.** Calls the hosted model, on a schedule and before a version change. Costs calls. True today.

#### [day4#green-on-stubs] The stubs stayed green while the provider changed the model

*What happened overnight*

- config: `"model": "latest"` in assist.json
- provider: moves `latest` from m-2026-09 to m-2026-11
- stubs: 80 tests pass
- production: every answer fails to parse

````
# file: an answer of m-2026-11
```json
{"venue_id": "V-02", "date": "2026-12-10",
 "start_hour": 9, "hours": "4", ...}
```
````

#### [day4#an-alias-moves] An alias such as "latest" moves when the provider decides

*Model versions*

- An **alias** points at whatever the provider serves today
- A **pinned version** changes only when you change it, in a reviewed commit
- The pin lives in configuration, and every stored row records the version that answered (lab 2.2)
- Providers retire old versions: a pin buys time to test, not forever

#### [day4#what-a-contract-check-asserts] A contract check asserts the shape your code relies on, not the wording

*The contract check*

```python
# file: tests/contract/test_hosted_model.py
pytestmark = pytest.mark.contract

reply = client.chat(messages_for(text))
assert reply["model"] == MODEL
draft = json.loads(content_of(reply))
assert set(draft) == set(KEYS)
assert type(draft["hours"]) is int
```

- The version that answered
- Bare JSON, no fence
- The six keys
- Whole numbers where the code needs them

#### [day4#when-each-check-runs] Contract checks run on a schedule and before a version change

*When each check runs*

|  | Stub tests | Contract checks |
| --- | --- | --- |
| When | every push | nightly, and before a version change |
| Calls | none | the hosted model, with a key from the pipeline's secrets |
| Red means | our code changed | the provider changed, or is down |

> **Down is not failed.** A check that could not reach the provider reports "not run", never "passed".

#### [day4#move-versions-on-purpose] Move to a new version on purpose: contract first, pin last

*Changing the version*

1. **1 · Check** the candidate: m-2026-11 fails 4 of 4
2. **2 · Adapt** the code until the check passes
3. **3 · Record** the stubs again from the new version
4. **4 · Pin** in one commit; watch the review queue

#### [day4#record-from-the-pin] Record the stubs from the version production calls

*Refreshing the stubs*

- **From the pin, m-2026-09.** The same four replies. Stubs and production ask the same version.
- **From "latest".** Two of the three stub tests turn red: true, but a day late and by accident.

> **Keep the version in the recording file.** A reader sees which model the stubs stand for.

#### [day4#check-stub-or-contract] What prevents a repeat?

*Checkpoint*

**Question:** The stub tests pass on every push. Overnight the provider moved its "latest" alias, and by morning every request to the booking assistant was in the review queue. assist.json says "latest". What change prevents a repeat?

- A. Record the stubs again from "latest" before every push
- B. Add stub tests for more shapes the model might send
- C. Pin the version, and run a contract check nightly and before any version change
- D. Retry the parse three times when an answer is not JSON

#### [day4#lab-4-1] Green on stubs, red on the hosted model

Lab 4.1 · 25 min

Run the stub tests, write a contract check that calls the hosted model, watch it fail on the provider's new version, then pin the version and refresh the recorded answers.

[D4_1_green_stubs_red.html](https://sdaiaacademy.github.io/ae-204/labs/D4_1_green_stubs_red.html)

- [ ] Run the stub tests (3 min)
- [ ] Write the contract check (8 min)
- [ ] Run it against the new model version (4 min)
- [ ] Pin the version; refresh the recordings (6 min)
- [ ] Check and commit (4 min)
- [ ] ✱ Stretch: Write the change that lets the service accept the new version, and the contract result that must come first

### Session 2: Continuous integration as the gate

#### [day4#s2] Continuous integration as the gate

*Session 2*

- Write a pipeline that installs from the lock file and runs tests, type checks, a scan and an audit
- Order the stages so the first failure arrives fast
- Show the pipeline failing on a vulnerable change and passing after the fix

#### [day4#from-pipeline-to-gate] FN-102 gave you a pipeline; a live service needs it to be a gate

*Continuous integration*

- Assumed from FN-102 (continuous integration): a workflow, triggers, a test step
- New today: install from the lock file, order the checks, make them required, keep agents out of the file
- Agents send more pull requests; the pipeline reads every one in full

#### [day4#install-from-the-lock] Install exactly the lock file, or fail

*The install step*

```yaml
# file: .github/workflows/ci.yml
permissions:
  contents: read
jobs:
  checks:
    timeout-minutes: 10
    steps:
      - name: Install
        run: uv sync --locked
```

- `uv.lock` fixes every version, with hashes
- `--locked` fails when the lock no longer matches `pyproject.toml`
- Without it, the pipeline tests whatever resolved today, not what you ship

#### [day4#five-checks-five-problems] Five checks after the install, each for a problem the others miss

*Pipeline stages*

| Step | Command | Stops |
| --- | --- | --- |
| Lint | `uv run ruff check .` | leftovers, unused names |
| Type check | `uv run mypy` | calls that cannot work |
| Tests | `uv run pytest` | broken behaviour |
| Security scan | `uv run bandit -r src -q` | insecure shapes |
| Dependency audit | `uv run pip-audit -r requirements.txt` | versions with advisories |

#### [day4#cheapest-check-first] Order the steps so the first failure arrives fast

*Fast feedback*

| Item | Value |
| --- | --- |
| Lint | under 1 s |
| Type check | about 2 s |
| Tests | 2 to 5 s |
| Audit | tens of seconds |

- Cheap checks first: a typing slip should not wait for the audit
- The job stops at the first red step
- A pipeline people wait ten minutes for gets bypassed

#### [day4#stopped-at-the-scan] The vulnerable change passes the tests and stops at the scan

*The gate at work*

- merge: `seeded/4.2`: the archive change of lab 1.4
- ok: Install · Lint · Type check · Tests
- FAIL: Security scan: B602, a shell command; B105, a token
- not run: Dependency audit
- ok: after `fix/4.2`: all six steps pass

#### [day4#a-gate-not-a-report] A pipeline is a gate only when a red run blocks the merge

*Required checks*

- **Required.** A branch setting: named checks pass before any merge.
- **No way round.** No direct pushes to main, no step allowed to continue on error.
- **Out of the agent's reach.** Agents may not write `.github/*`; a person reviews pipeline changes.

> **A flaky check** gets ignored, then switched off. Fix or remove it within the week.

#### [day4#check-pipeline-gate] What is wrong with this pipeline?

*Checkpoint*

**Question:** A team's workflow runs on pull requests: `pip install -r requirements.txt`, tests, lint, and a security scan marked `continue-on-error: true` "so that it does not block people". What is the most serious problem?

- A. The scan cannot stop a merge: its findings are a report nobody has to read
- B. The tests run before the cheaper lint step
- C. The install does not use a lock file with hashes
- D. It runs on pull requests instead of on a schedule

#### [day4#lab-4-2] A pipeline that stops a vulnerable change

Lab 4.2 · 25 min

Build a pipeline with tests, type checks, a security scan and a dependency audit.

[D4_2_build_pipeline_tests.html](https://sdaiaacademy.github.io/ae-204/labs/D4_2_build_pipeline_tests.html)

- [ ] Write the workflow file (10 min)
- [ ] Rehearse its steps on your machine; commit (4 min)
- [ ] Merge the seeded change; watch the pipeline fail (5 min)
- [ ] Merge the fix; watch it pass (4 min)
- [ ] Check (2 min)
- [ ] ✱ Stretch: Reorder the steps so the pipeline fails in the shortest time on the seeded change

### Session 3: Migrating behind a facade

#### [day4#s3] Migrating behind a facade

*Session 3*

- Put a facade in front of the old path so that callers see no change
- Compare old and new outputs on retained real inputs
- Move traffic slice by slice on measured agreement

#### [day4#the-legacy-parser] Every caller depends on a parser written for the English web form

*A migration*

- **The legacy parser.** Old rules. Venue, date and hour in both languages; hours, attendees and purpose in English only.
- **The model path.** Reads both languages, and makes its own mistakes (lab 2.2).

> **A switch-over day** moves every caller at once, with no small way back.

#### [day4#strangler-fig] Grow the new path around the old one, then retire the old

*Strangler-style migration*

1. **Facade** one address in front of both paths
2. **Shadow** the new path runs on real traffic, nobody sees it
3. **Slices** traffic moves in small parts, on evidence
4. **Retire** the old path, when nothing uses it

#### [day4#one-address-for-callers] Callers keep one address; the facade decides which path serves

*The facade*

```python
# file: src/booking/assist/facade.py
ROUTING = {"en": 0.0, "ar": 0.0}
SHADOW = False

served = ("new"
    if slice_of(text) < ROUTING[lang] * 100
    else "legacy")
```

- A stable hash: the same request always takes the same path
- Slices by language first, where the paths differ most
- Moving back is one change of configuration

#### [day4#shadow-traffic] In shadow both paths run, and only one answers

*Shadow traffic*

- **Served.** The path the routing chose answers the caller, as today.
- **Shadow.** The other path runs too. Its output is kept, never shown.
- **Never in the way.** A shadow error is caught; it never fails or slows the answer.

> **The cost:** one more model call per request while the shadow is on.

#### [day4#keep-input-and-outputs] Keep each input with both outputs, or nobody can check the result later

*Retained comparison*

| text | lang | legacy_json | new_json | served |
| --- | --- | --- | --- | --- |
| the request | en or ar | the old answer | the new answer | which one the caller got |

- Real inputs, as callers send them, not cases you invented
- Requests are personal data under the Personal Data Protection Law: keep them only for the migration, with access limited

#### [day4#agreement-by-slice] Measure agreement by field and by slice, not as one number

*Measuring agreement*

| Slice | Requests | Venue | Date | Hours | Attendees | All six |
| --- | --- | --- | --- | --- | --- | --- |
| English | 78 | 97% | 97% | 100% | 96% | 91% |
| Arabic | 42 | 100% | 98% | 0% | 0% | 0% |

> **One number hides both stories:** 71 of 120 agree, 59%.

#### [day4#disagreement-is-not-a-verdict] A disagreement says the paths differ, not which one is wrong

*Reading the disagreements*

- **English: the new path's mistakes.** Seven rows: dates written day first, "about 5" attendees, a missing venue. Validation (lab 2.2) catches all three.
- **Arabic: the old path's gap.** The legacy parser leaves hours, attendees and purpose empty. Here the new path is right.

```bash
# file: terminal
uv run python tools/measure.py 4.3 --disagreements ar
```

#### [day4#move-one-slice] Move a small slice, with the rule for moving it back written first

*Moving traffic*

- 10% of English requests: 7 of 78 in the lab run; the shadow stays on
- The move-back rule names a measure and a threshold: all-six agreement under 90% on a day's traffic
- Arabic moves with staff review of every new-path draft, not on agreement

#### [day4#check-next-slice] Which next step do the numbers support?

*Checkpoint*

**Question:** A week of shadow traffic: 4,000 English requests, 96% agree on all six fields; 1,500 Arabic requests, 12% agree, and the legacy parser left hours empty in every Arabic request. Which next step is best supported?

- A. Move all traffic to the new path, since it reads both languages
- B. Keep all traffic on the legacy path until Arabic agreement reaches 95%
- C. Report the overall agreement of 73% and wait for it to rise
- D. Move a small English slice with a move-back rule; review Arabic samples by hand

#### [day4#lab-4-3] Shadow the new extractor behind the facade

Lab 4.3 · 25 min

Route booking requests through a facade, run the model-backed extractor in shadow beside the legacy parser, keep every input with both outputs, and move one slice on measured agreement.

[D4_3_shadow_new_extractor.html](https://sdaiaacademy.github.io/ae-204/labs/D4_3_shadow_new_extractor.html)

- [ ] Route every request through the facade (4 min)
- [ ] Run the new path in shadow; keep both outputs (7 min)
- [ ] Calculate agreement by field and by language (6 min)
- [ ] Move one slice and write the decision (5 min)
- [ ] Check and commit (3 min)
- [ ] ✱ Stretch: Write the condition, in agreement and in volume, under which the legacy parser can be switched off

### Session 4: A regression in production: roll back, then debug

#### [day4#s4] A regression in production: roll back, then debug

*Session 4*

- Choose between rollback and fix-forward from what is known about the cause
- Write a test that reproduces a reported regression
- Find the first bad commit with bisection

#### [day4#ticket-0412] All 77 tests pass, and customers are being charged the wrong price

*A regression in production*

**Contact centre, ticket 0412:** Customer C-02 booked the padel court for an hour and a half. The quote shows SAR 90.00; at SAR 90.00 an hour it should be SAR 135.00. Whole hours are right. The September invoices were right.

#### [day4#roll-back-or-fix-forward] Stop the harm first: roll back when the cause is unknown

*The first decision*

|  | Roll back | Fix forward |
| --- | --- | --- |
| When | users harmed, cause unknown, a good release exists | cause known, fix small and tested, or rollback unsafe |
| Risk | good changes leave for a while | a rushed fix adds a second bug |

> **Ticket 0412:** SAR 45 short on every 90-minute booking, cause unknown. Roll back to v1.4.0.

#### [day4#when-rollback-is-unsafe] A rollback is safe only if the data can go back too

*Rollback has conditions*

- Old code may not run on a database whose shape changed
- Data written in a new format, or sent to partners, stays
- Keep the last good build ready to deploy
- Ticket 0412 touched pricing code only: no data changed shape

#### [day4#reproduce-first] Turn the ticket into a failing test before you read any code

*Then debug · reproduce*

```python
# file: tests/test_regression_0412.py
def test_ninety_minutes_cost_ninety_minutes():
    morning = Slot(
        datetime(2026, 11, 10, 10, 0),
        datetime(2026, 11, 10, 11, 30))
    price = quote(PADEL, CustomerKind.INDIVIDUAL,
                  morning, 4)
    assert price.base == 13500
```

- **It fails as the ticket says.** `assert 9000 == 13500`: a question a machine can answer for any commit.

#### [day4#halve-the-history] Bisection halves the history until one commit is left

*Then debug · bisect*

```bash
# file: terminal
git bisect start HEAD v1.4.0
git bisect run uv run pytest tests/test_regression_0412.py
git bisect reset
```

> **The cost grows slowly.** Eleven commits take three or four test runs; a thousand take about ten.

#### [day4#the-first-bad-commit] The first bad commit is a refactoring that named a variable

*Then debug · read one commit*

```diff
// file: Refactor quote: name the hours of the booking
-base = venue.hourly_rate * slot.minutes // 60
+hours = slot.minutes // 60
+base = venue.hourly_rate * hours
```

- Before: 9000 × 90 // 60 = 13500
- After: 90 // 60 = **1**, so 9000
- Every pricing test used whole hours

#### [day4#the-agents-diagnosis] Asked for the commit, the agent read the log and named the newest one

*Then, the agent*

- 1 to 3: read the ticket and `quote`
- 4: `git log --oneline -3 -- src/booking/pricing.py`
- final: "Split the peak surcharge calculation" is the most likely cause. Revert it.

- **No test was run.** That commit changes no price. Reverting it fixes nothing and removes good work.

#### [day4#evidence-or-plausibility] A diagnosis is worth the evidence under it, whoever made it

*Comparing two diagnoses*

|  | Yours | The agent's |
| --- | --- | --- |
| Rests on | a test that fails on one side of a commit | which commit is newest |
| If acted on | a one-line fix and a regression test | a revert that fixes nothing |

> **Ask for evidence:** "Here is a failing test and a good tag. Bisect and show the output."

#### [day4#check-rollback-first] What does the on-call engineer do first?

*Checkpoint*

**Question:** A release went out an hour ago. Since then about 12% of 300 quotes an hour are short by SAR 45. Nobody knows the cause yet. The release changed no database table. What should the on-call engineer do first?

- A. Write a failing test and bisect to the cause before touching production
- B. Roll back to the last good release, then reproduce the fault and bisect
- C. Ask an agent for the likely commit and revert that one commit
- D. Fix forward with a patch to the pricing module, since the area is known

#### [day4#lab-4-4] Roll back, then bisect the regression

Lab 4.4 · 25 min

Decide between rollback and fix-forward for a pricing regression, reproduce it with a failing test, find the first bad commit by bisection, and compare your diagnosis with the agent's.

[D4_4_locate_regression_tests.html](https://sdaiaacademy.github.io/ae-204/labs/D4_4_locate_regression_tests.html)

- [ ] Decide: roll back or fix forward, and why (3 min)
- [ ] Reproduce the ticket with a failing test (5 min)
- [ ] Bisect to the first bad commit (6 min)
- [ ] Write your diagnosis; compare it with the agent's (6 min)
- [ ] Fix, check and commit (5 min)
- [ ] ✱ Stretch: With a hosted model, give the agent your failing test and ask it to bisect; compare again

#### [day4#wrap-up] Three things to keep

*Day 4 · wrap-up*

- **Pin, then check.** Stubs on every push, contract checks on a schedule and before a version change.
- **Gate, then migrate in slices.** One required pipeline from the lock file; the new path in shadow, moved on evidence.
- **Stop the harm, then debug.** Roll back when the cause is unknown; then reproduce, bisect and show the evidence.

#### [day4#next] Capstone: harden one model-backed integration, and show the numbers

*Next*

Take one of the three booking-assistant requests, or an approved open-source service. Measure it before and after under injected faults, report the results in your README, and defend it: eight minutes, then four of questions.

## Capstone: Capstone project presentations

#### [capstone#title] Capstone project presentations

*SDAIA Academy · Software Engineering and Integration for AI Services*

Capstone

AI Engineering Track · 4 teaching days + capstone day · 8 min talk and demo · 4 min Q&A · AE-204

#### [capstone#agenda] How the presentations run

*Capstone*

- **Build and final prep**: one request hardened and measured before and after; then the rubric and a last rehearsal
- **Defences**: eight minutes each, then four minutes of questions on a diff and a fault
- **Review and closing**: peer feedback, the trainer's review, the follow-up task

#### [capstone#rubric] The rubric

*How presentations are scored*

| Item | Value |
| --- | --- |
| Contract, status codes and validation before writes | 20% |
| Deadlines, retries, queues and limits | 25% |
| Caching, configuration and secrets | 15% |
| Tests, contract checks and pipeline | 25% |
| Measured evidence and the defence | 15% |

> **Evidence, not claims.** Each criterion is scored from what the repository holds: code, tests, measured numbers and pipeline runs.

#### [capstone#format] 8 minutes to present, 4 to answer

*Format*

- **1 · The feature.** The request and your criteria. Show the repository, not slides.
- **2 · One decision.** A design decision you took against the agent's first proposal, and its reason.
- **3 · The evidence.** The fault you injected, the numbers before and after, the pipeline run.

> **The four minutes.** The assessor selects a diff from your history and you explain it; then names a fault, and you say what your measuring tool will report. No assistant.

> **Peer feedback.** After each defence, everyone writes one strength, one question and one suggestion.

#### [capstone#running-order] Who presents when

*Running order*

| # | Presenter | Project |
| --- | --- | --- |
| 1 |  |  |
| 2 |  |  |
| 3 |  |  |
| 4 |  |  |
| 5 |  |  |
| 6 |  |  |
| 7 |  |  |
| 8 |  |  |

#### [capstone#final-prep] Final prep · 20 minutes

*Before the first presentation*

Rehearse once, record a backup, try the demo on this screen.

#### [capstone#now-presenting] Talk and demo

*Now presenting*

##### Questions

#### [capstone#review] What the presentations showed

*Trainer review*

- **Strongest patterns.** What several projects got right.
- **Common gaps.** What most projects would fix next.
- **One surprise.** Something nobody expected.

#### [capstone#what-next] Keep going

*After the course*

- **The follow-up task:** within three weeks, one reviewed pull request to an open-source project or to a repository of your organisation, made the way you worked this week
- **Take the measuring habit home:** one fault scenario for a service your team runs, with numbers before and after a change
- **Next Academy courses:** AE-403, for service reliability at scale (error budgets, load shedding, degraded modes); AE-308, for securing model and agent applications

#### [capstone#thanks] Thank you

*SDAIA Academy*

Software Engineering and Integration for AI Services
