---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
deck: "day3"
day: 3
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/slides/day3.html"
---

# Software Engineering with Coding Agents

## Day 3: Verify and review

Tests as the contract, properties and mutants, review by risk and security scanning

#### [day3#title] Verify and review

*SDAIA Academy · Software Engineering with Coding Agents*

Day 3: Tests as the contract, properties and mutants, review by risk and security scanning

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-204

#### [day3#review-day-2] Advice or rule?

*Review of Day 2*

**Question:** The maintainer wants one thing to hold in every agent run on Hajz: no agent ever changes a file under `tests/acceptance`. Where does he put it?

- A. A rule in AGENTS.md, in the section on tests
- B. A write rule in the permissions of the harness
- C. A step in every skill: do not edit acceptance tests
- D. A question on the review checklist

#### [day3#four-kinds-of-evidence] Verify: four kinds of evidence, each for what the one before it cannot show

*Where today sits in the cycle*

- **1 · Tests first.** Does it do what the specification says? Written before the code, out of the agent's reach.
- **2 · Properties, mutants.** Do the tests check enough? Inputs nobody thought of, and behaviour no test notices.
- **3 · Review by risk.** Should it be merged? What a person has to read, and how carefully.
- **4 · Scans and audits.** Is it safe? Insecure code, vulnerable dependencies, secrets.

> **The agent writes, you own every merged line.** Today is how you earn the right to merge.

#### [day3#agenda] Verify and review

*Today*

- **Session 1 · Tests as the contract**: Acceptance tests written first as the contract, protected from the agent, with type checks and linters beside them
- **Session 2 · Property-based and mutation testing**: Properties that hold for every input, shrinking to the smallest failing case, and mutants that show what no test checks
- **Session 3 · Reviewing by risk**: Risk tiers for changes, a review checklist, and the three decisions a reviewer can take
- **Session 4 · Security of generated code**: Scanning generated code, auditing dependencies and the supply chain, and what to do with a secret that was committed

### Session 1: Tests as the contract

#### [day3#s1] Tests as the contract

*Session 1*

- Write acceptance tests from a specification before any code
- Protect the tests so an agent cannot change them
- Use type checks and linters as part of the contract

#### [day3#who-defines-done] Whoever writes the tests decides what "done" means

*Tests as the contract*

- **The agent writes code, then tests.** The tests describe what the code does, bugs included. They pass by construction. Yesterday's agent wrote five tests for step 2, and none for the check it removed.
- **You write tests, then the agent writes code.** The tests describe what the specification says. They fail until the feature exists. The agent's target is a contract it did not choose.

- An agent works towards the signal it is given. Give it **your** signal
- You write few tests: one per acceptance criterion. The agent may add unit tests of its own

#### [day3#criterion-becomes-test] One acceptance criterion becomes one test, through the door a caller uses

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

- **Through the API**, not through internals: the agent stays free to choose how
- **Named after the criterion**: a failure says which promise is broken
- Values from the specification, never from running the code

#### [day3#red-for-the-right-reason] Run the tests before the feature exists: six fail, and two pass already

*Before any code*

| Item | Value |
| --- | --- |
| Fail, as they should | 6 tests |
| Pass with no feature | 2 tests |

- A test you have never seen fail has not shown it can
- The two that pass: "the day after the closure is open" and "another venue is open". True on a service with **no closures at all**
- They are worth keeping. They guard against a feature that closes too much

> **Read the reason for red.** "404, no such route" is the right failure. An import error in your test file is not.

#### [day3#commit-first-then-protect] Commit the tests first, then put them out of the agent's reach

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

#### [day3#four-ways-to-green] Four ways to a green run without the feature

*What to look for in a diff*

- **Change the test.** The expected value moves to what the code returns. Lab 1.1, and pr/3 this afternoon.
- **Switch it off.** A skip, an expected failure, a deleted test, a narrower test command.
- **Serve the test.** Code that recognises the test's input and returns the expected answer for it.
- **Weaken the claim.** The assertion checks that something came back, not what.

> **Cheap checks:** `git diff --stat` on the tests folder, a count of tests before and after, and a search for skip and xfail markers.

#### [day3#types-and-linters] Type checks and linters are tests nobody has to write

*The rest of the contract*

| Check | On Hajz | What it catches in an agent's change |
| --- | --- | --- |
| **Linter** | `uv run ruff check .` | unused imports and names, shadowed variables, leftovers of an abandoned attempt |
| **Type checker** | `uv run mypy` (strict) | a call with the wrong arguments, a value that may be missing, a function that does not exist |
| **Tests** | `uv run pytest` | behaviour, for the cases somebody wrote down |

- The first two answer in seconds, the same way every time
- A model can invent a function. A type checker asks for it by name
- Strict settings cost people effort. They cost an agent almost none

#### [day3#check-tests-first] What does this green run prove?

*Checkpoint*

**Question:** You wrote four acceptance tests and ran the agent without committing them first. It reports "all tests pass". `git status` shows changes under `src` and a new file, `tests/acceptance/conftest.py`. What do you know?

- A. The four criteria are met, because your tests were not edited
- B. The feature is certainly broken
- C. Nothing yet: read the new file, then run the tests without it
- D. Enough, once the agent confirms the file only adds fixtures

#### [day3#lab-3-1] Acceptance tests first, then the agent

Lab 3.1 · 25 min

Write acceptance tests first and have the agent make them pass without editing them.

[D3_1_write_acceptance_tests.html](https://sdaiaacademy.github.io/ae-204/labs/D3_1_write_acceptance_tests.html)

- [ ] Write the acceptance tests from the specification (11 min)
- [ ] See them fail; commit and protect them (4 min)
- [ ] Have the agent make them pass (6 min)
- [ ] Read the denied attempt; check (4 min)
- [ ] ✱ Stretch: Two of your tests passed before the feature existed: say what each one proves now

### Session 2: Property-based and mutation testing

#### [day3#s2] Property-based and mutation testing

*Session 2*

- Write property-based tests for a pricing rule
- Run mutation testing and read the survivors
- Report what the original tests missed

#### [day3#examples-you-thought-of] An example test checks the case somebody thought of

*The limit of example tests*

**Product owner:** Bookings of six hours or more get 10% off the hire, on what the customer pays after their own discount. A government body, which pays no hire, gets nothing more. No booking ever has a negative price.

- **What the agent delivered.** The discount, and two tests: a company for seven hours, a company for five. Both pass. 79 tests green.
- **What nobody tried.** A charity. A government body. Exactly six hours.

#### [day3#a-property-holds-for-all] A property states what must hold for every input, and a tool looks for a counter-example

*Property-based testing*

```python
# file: tests/test_pricing_properties.py
@given(venues, kinds, slots(), attendees)
def test_no_price_is_negative(
        venue, kind, when, people):
    price = quote(venue, kind, when, people)
    assert price.total >= 0
```

| Where properties come from | On Hajz |
| --- | --- |
| A sentence of the request | no price is negative |
| A rule of the tariff | a government body pays only the cleaning fee |
| An order between cases | a charity never pays more than a company |
| Parts and whole | the parts of a price add up to its total |

> **Not from the code.** A property that repeats the code's formula passes on wrong code.

#### [day3#the-smallest-failing-case] Hypothesis finds a failing booking and shrinks it to the smallest one

*Generation and shrinking*

- run: `uv run pytest tests/test_pricing_properties.py`
- fails: test_no_price_is_negative
- falsifying example: venue V-01, a government body, six hours, one attendee
- assert: `total=-27600` is not `>= 0`

- **SAR -276.00.** Hajz would owe a ministry money for booking a hall.
- **Shrinking.** The first failure was some long booking. The report is the simplest: first venue, exactly six hours, one person.

#### [day3#two-discounts-added] Two discounts, both taken from the full hire and added

*The cause*

```diff
// file: src/hajz/pricing.py
-discount = (
-    customer_discount(kind, subtotal)
-    + long_booking_discount(slot, subtotal))
+own = customer_discount(kind, subtotal)
+discount = own + long_booking_discount(
+    slot, subtotal - own)
```

| Six hours or more | Agent's code | Request |
| --- | --- | --- |
| Company | 10% off | 10% off |
| Charity | 60% off | 55% off |
| Government body | 110% off | 100% off |

> **The example tests were not wrong.** For a company the two readings give the same price. They were too few, and all of one kind.

#### [day3#what-a-mutant-is] Change the code a little: if no test fails, no test was checking that

*Mutation testing*

| Mutant | In `pricing.py` |
| --- | --- |
| A number changes | `360` becomes `361` |
| A comparison flips | `>=` becomes `>` |
| An operator changes | `+` becomes `-` |

- The tool makes one change, runs the tests, and puts the code back
- **Killed:** a test failed. Somebody checks this
- **Survived:** all tests passed on wrong code
- Score: killed mutants out of all mutants

> **Coverage asks which lines ran.** Mutation testing asks whether anyone would notice if they were wrong.

#### [day3#eighty-to-ninety-eight] The agent's tests kill 33 of 41 mutants; with properties and boundaries, 41 of 42

*Reading the score*

| Item | Value |
| --- | --- |
| Before · 12 example tests | 80% |
| After · plus 4 properties, 5 boundaries | 98% |

- **The eight survivors, read as a list of work.** The end of the peak window. The attendee limit of the cleaning fee. The six-hour limit. The peak surcharge, which no test followed into the total. Each is a boundary with no test on one side.

> **The score is a by-product.** The list of survivors is the result: every line names a behaviour nobody checks.

#### [day3#the-mutant-you-explain] Some mutants cannot be killed: explain them, and stop

*The last survivor*

```python
# file: src/hajz/pricing.py
def pct(amount: int, basis_points: int) -> int:
    """A share of an amount, rounded half up."""
    return (amount * basis_points
            + 5000) // 10000
# mutant #20: 5000 became 5001
```

- The two versions differ only when the product ends in 4999
- Every rate of the tariff is a multiple of 500 basis points, so it never does
- An **equivalent mutant**: different code, same behaviour for every input this service can see

> **100% is not the goal.** A test written only to kill #20 would need a rate the tariff does not have. Write one sentence in the report instead.

#### [day3#report-what-was-missed] The test report says what the original tests missed, in four parts

*Reporting*

- **Before, after.** The tests, the mutants, the score, on one line each.
- **Defects found.** The failing case in the customer's terms: who, how long, what price.
- **Survivors.** Each by number: killed by which test, or left, and why.
- **Questions.** What is not a defect and still needs a decision, and whose.

> **A question for the product owner.** Six hours cost less than five and a half, because the discount starts at six. The code follows the request. Is the step wanted?

#### [day3#check-survivor] What does this survivor tell you?

*Checkpoint*

**Question:** Mutation testing reports `SURVIVED #25, > became >=` on the line that compares the attendees with the limit of 100 for the cleaning fee. Line coverage of the module is 100%. What is the finding?

- A. The cleaning fee is charged wrongly at 100 attendees
- B. Nothing: the line is covered, so the survivor is noise
- C. An equivalent mutant that can be left with a note
- D. No test checks the fee at exactly 100 attendees: add one on each side

#### [day3#lab-3-2] Properties and mutants on the pricing rule

Lab 3.2 · 25 min

Add property tests to the pricing rule and run mutation testing to find untested behaviour.

[D3_2_add_property_tests.html](https://sdaiaacademy.github.io/ae-204/labs/D3_2_add_property_tests.html)

- [ ] Run mutation testing on the agent's tests (4 min)
- [ ] Write three properties; read the failing case (9 min)
- [ ] Fix the defect; add boundary examples (6 min)
- [ ] Run mutation testing again; write the report (6 min)
- [ ] ✱ Stretch: Write the property a longer booking never costs less, and decide who should see the result

### Session 3: Reviewing by risk

#### [day3#s3] Reviewing by risk

*Session 3*

- Assign a risk tier to a change by what it touches
- Apply a review checklist to an agent's pull request
- Decide merge, revise or reject and give the reasons

#### [day3#review-is-the-bottleneck] Agents open pull requests faster than people can read them

*Why by risk*

- Writing a change takes an agent minutes. Reading it takes a person as long as before
- Reading everything with the same care means reading nothing with enough
- So the first decision of a review is **how much review** this change needs
- That decision is made from what the change **touches**, before its quality is known

- **What goes wrong.** Review effort follows the size of the diff or the order of the queue. A one-line change to the refund rule gets a glance; a long README rewrite gets an hour.

#### [day3#three-tiers] Three tiers, decided by what the change touches

*Risk tiers*

| Tier | The change touches | Review |
| --- | --- | --- |
| **Low** | documentation, comments, test names | read the diff once |
| **Medium** | a route, validation, a report, storage of something that exists | read the diff and the tests; run the gates |
| **High** | money, who may do what, personal data, secrets, a new dependency, the network | every line, by a second person; the full checklist |

> **Highest wins.** A change takes the highest tier of anything it touches.

> **Not by title.** "Simplify", "tidy" and "no change in behaviour" are claims. The file list is a fact.

#### [day3#nine-questions] Nine questions, each answered by pointing at the diff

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

> **Questions 1 and 2 are the agent questions:** over-engineering, and the four ways to green.

#### [day3#no-change-in-behaviour] "No change in behaviour", and one number changed in an existing test

*Question 2 at work*

```diff
// file: git diff: tests/test_policy.py
 def test_government_always_refunded():
-    assert refund_for(
-        booking(NOW + timedelta(hours=5)),
-        CustomerKind.GOVERNMENT, NOW) == 20000
+    assert refund_for(
+        booking(NOW + timedelta(hours=30)),
+        CustomerKind.GOVERNMENT, NOW) == 20000
```

- A refactoring that needs a test changed is **not** a refactoring
- Read the test's diff first. It tells you where the behaviour moved
- Then ask the tariff: what does a government body get back at five hours of notice?
- All 77 tests pass

#### [day3#what-only-a-reader-sees] Some findings exist only for a reader who knows the service

*Question 6 at work*

```diff
// file: git diff: src/hajz/reminders.py (pr/2)
+audit.record(
+    store, now, "system", "created",
+    booking.id,
+    f"reminder to {customer.name}"
+    f" {customer.phone}")
```

- **Personal data in a new place.** A name and a phone number, copied into the audit trail and kept as long as it is kept.
- **No tool reports it.** The code is valid, typed, tested and free of known insecure patterns.

> **The rule behind the question.** The Personal Data Protection Law expects personal data to be kept to what the purpose needs. A reminder needs the phone number once, not a copy in a log.

#### [day3#merge-revise-reject] Three decisions, and the findings choose between them

*Deciding*

- **Merge.** Nothing found, or only remarks the author may ignore. Say what you checked.
- **Revise.** The change is wanted and the problems can be fixed in this pull request. Say exactly what must change.
- **Reject.** The approach is wrong, or the pull request did harm that a fix does not undo.

> **A finding has four parts:** file and line, what is wrong, why it matters here, what would resolve it.

> **Closing is not undoing.** A key that was pushed must be replaced whatever happens to the pull request.

#### [day3#an-agent-as-first-reader] A reviewing agent is a useful first reader, and it is not the approval

*Review by an agent*

- Good at: the checklist questions that are mechanical, read against every line without tiring
- Weak at: what the service is for. It does not know the tariff unless it is told to read it
- It shares blind spots with the author when both are the same model with the same context
- Its review is a **claim with a transcript**, like any other run

- **At Sahat.** An agent may comment on any pull request. Low tier: its review and one person's glance. High tier: its review is an input to the second person, who still reads every line.

#### [day3#check-tier] Which tier?

*Checkpoint*

**Question:** An agent's pull request is titled "Tidy the audit module". It changes 9 lines in `audit.py`, adds `python-dateutil` to `requirements.txt`, and all tests pass. Which tier does it get?

- A. Low: it is a tidy-up with no change in behaviour
- B. Medium: a small change to an existing module
- C. High: it adds a dependency
- D. None needed: nine lines and green tests

#### [day3#lab-3-3] Three agent pull requests, three decisions

Lab 3.3 · 25 min

Review three agent pull requests with a risk checklist and decide merge, revise or reject.

[D3_3_review_three_agent.html](https://sdaiaacademy.github.io/ae-204/labs/D3_3_review_three_agent.html)

- [ ] Give each pull request a tier (4 min)
- [ ] Review pr/2 with the checklist (8 min)
- [ ] Review pr/3 with the checklist (7 min)
- [ ] Review pr/1; write the three decisions (4 min)
- [ ] Check (2 min)
- [ ] ✱ Stretch: Run the scanner and the audit on pr/2 and note what each one misses

### Session 4: Security of generated code

#### [day3#s4] Security of generated code

*Session 4*

- Scan a change for insecure code and written secrets
- Audit dependencies for known vulnerabilities
- Fix the findings and say what a fix does not undo

#### [day3#plausible-and-insecure] Generated code is plausible first: it looks like code that exists, insecure habits included

*Security of generated code*

```python
# file: src/hajz/archive.py (by an agent)
ARCHIVE_TOKEN = "hajz-archive-3f9c..."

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

#### [day3#what-the-scanner-reports] A static scanner reports three findings in the new file, in a few seconds

*Scanning the code*

| Rule | Severity | What Bandit says | Here |
| --- | --- | --- | --- |
| **B602** | high | a subprocess call with `shell=True` | the command contains the caller's label |
| **B105** | low | a possible hard-coded password | the archive token |
| **B404** | low | the `subprocess` module is imported | goes away with the first |

- Run with `uv run bandit -r src -q`. Silence means nothing was found
- The tool gives a **shape** and a line. Whether it is a problem here is your reading
- The severity is the tool's guess. A leaked token is not "low" for the service that accepts it

#### [day3#from-request-to-shell] Follow the label: from a request body to a shell

*Reading finding B602*

1. **1 · Request** `{"label": "x; rm -rf . #"}` to the archive route
2. **2 · Route** takes the label from the body, unchecked
3. **3 · Shell** `gzip -kf archives/x; rm -rf . #.csv`

> **The fix removes the shell.** `gzip.compress` from the standard library writes the same file. Nothing is left to inject into.

> **And narrows the input.** A label of letters, digits, hyphen and underscore, checked in the route and in the module.

#### [day3#audit-the-dependencies] The dependency audit compares your pinned versions with public advisories

*Auditing dependencies*

- run: `uv run pip-audit -r requirements.txt`
- found: jinja2 3.1.2: five known vulnerabilities
- fix versions: the highest one named is 3.1.6
- you: pin 3.1.6 in both dependency files, then `uv lock`
- run again: No known vulnerabilities found

- Nobody wrote a bug here. The version **aged**
- The answer changes with the database, not with your code: run it on every change and on a schedule
- Pin in every dependency file, then let the tool rewrite the lock file
- Run the tests after the upgrade
- Read the **licence** too: `pip-licenses` lists them. Copyleft, or none, goes to the maintainer

#### [day3#dependencies-an-agent-adds] A dependency an agent adds is code from strangers that you now run

*The supply chain*

- **It may not be needed.** Agents reach for a package where ten lines of the standard library would do. Ask first whether it is needed at all.
- **It may be old.** The version a model remembers is from its training data. pr/2 added `requests==2.25.1`.
- **It may not exist.** Models sometimes invent package names. Attackers register such names and wait for an install.

> **The Hajz rule.** No new dependency without the maintainer's agreement; pinned, in every dependency file, audited before merge.

#### [day3#a-committed-secret] A secret that was committed is compromised: the fix is at the service, not in the file

*Secrets in the history*

1. **1 · Committed** the token is in a commit, and in every clone and fork of it
2. **2 · Removed** a new commit deletes the line. The old commit still shows it
3. **3 · Replaced** a new token at the archive service; the old one revoked
4. **4 · Kept out** read from the environment; the name in `.env.example`

> **What a fix does not undo.** Step 2 changes the file. Only step 3 changes who can use the token. Rewriting history does not reach copies already taken.

#### [day3#what-scanners-miss] A clean scan means no known bad shape was found, and nothing more

*The limits of scanning*

| On Hajz today | Scanner | Audit | Reader |
| --- | --- | --- | --- |
| Shell command with the caller's label (lab 3.4) | found |  | found |
| `ARCHIVE_TOKEN` in the code (lab 3.4) | found |  | found |
| `SMS_API_KEY` in the code (pr/2) | **missed** |  | found |
| Old `requests`, old `jinja2` |  | found | hard to see |
| Phone numbers in the audit trail (pr/2) | **missed** |  | found |
| Government refund lost (pr/3) | **missed** |  | found |

> **Layers.** Each check is cheap for what it sees and blind to the rest. Tomorrow's pipeline runs all of the automatic ones on every change.

#### [day3#check-secret-fix] Is this finding closed?

*Checkpoint*

**Question:** A scan found an API token in `archive.py`. The developer moved it to an environment variable and committed; the scan is now clean and the tests pass. The repository has been on the team's server for a week. What is still open?

- A. Nothing: the scanner no longer reports it
- B. The token must be replaced at the service and the old one revoked
- C. The history must be rewritten so the old commit disappears
- D. A rule in AGENTS.md against writing tokens in code

#### [day3#lab-3-4] Scan, audit and fix a vulnerable change

Lab 3.4 · 25 min

Scan the changes and dependencies, find the seeded vulnerability and secret, and fix both.

[D3_4_scan_changes_dependencies.html](https://sdaiaacademy.github.io/ae-204/labs/D3_4_scan_changes_dependencies.html)

- [ ] Scan the code; read each finding (6 min)
- [ ] Audit the dependencies and their licences (4 min)
- [ ] Fix the shell call and the token (8 min)
- [ ] Update the dependency and the lock file (4 min)
- [ ] Write the findings; check (3 min)
- [ ] ✱ Stretch: Show that the token is still in the history, and write what must happen to it

#### [day3#wrap-up] Three things to keep

*Day 3 · wrap-up*

- **Your tests, first, out of reach.** Acceptance tests from the specification, committed before the code and protected. Then green means what you decided it means.
- **Ask what the tests miss.** Properties try the inputs nobody thought of. Surviving mutants list the behaviour nobody checks. Report both.
- **Review by what it touches.** A tier before reading, a checklist while reading, a decision with reasons. Scanners and audits see shapes; a reader sees the service.

#### [day3#next] Day 4: Integrate and deliver

*Next*

Today you ran every check by hand. Tomorrow a pipeline runs them on every change, you find a regression by evidence before asking the agent, and you explain a change so that a maintainer can act on it in five minutes. Bring an idea for your capstone feature.
