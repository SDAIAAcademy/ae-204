---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.2.0"
deck: "day1"
day: 1
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/slides/day1.html"
---

# Software Engineering and Integration for AI Services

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
