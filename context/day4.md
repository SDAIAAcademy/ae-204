---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.8.0"
deck: "day4"
day: 4
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/slides/day4.html"
---

# Software Engineering and Integration for AI Services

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
2. **Gate every change** automatic checks, run on an install from the lock file, that block on red
3. **Migrate in slices** the old path and the new one side by side, compared
4. **Stop the harm first** back to the last good release, then find the cause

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

Course map: Day 4 of 4, session 1 of 4

#### [day4#stubs-and-contract-checks] Two kinds of test, for two different questions

*Testing a service that calls a model*

- **Recorded answers.** A stub replays answers recorded once. Every push, under a second, no key. True on the day of the recording.
- **The hosted model itself.** A contract check calls the real model, on a schedule and before a version change. Costs calls. True today.

#### [day4#green-on-stubs] The provider changed the model overnight: what did the tests see?

*One night*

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

#### [day4#an-alias-moves] An alias such as "latest" names whatever version the provider serves today

*Model versions*

- It moves when the provider decides
- A **pinned version** changes only when you change it, in a reviewed commit
- The pin lives in configuration, and every stored row records the version that answered (lab 2.2)
- Providers retire old versions: a pin buys time to test, not forever

#### [day4#what-a-contract-check-asserts] A contract check asserts the shape your code relies on, not the wording

*What it checks*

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
| Calls | none | the hosted model, with a key from a secret store |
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

[Open the lab](https://sdaiaacademy.github.io/ae-204/labs/D4_1_green_stubs_red.html)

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

Course map: Day 4 of 4, session 2 of 4

#### [day4#from-pipeline-to-gate] A live service needs its checks to be a gate, not a report

*The gate*

> **Recap.** A pipeline runs a project's checks in order; continuous integration (CI) runs it on every change before it joins the main branch.

- New today: install from the lock file, order the checks, make them required, keep agents out of the workflow file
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
- The run stops at the first red step
- A pipeline people wait ten minutes for gets bypassed

#### [day4#stopped-at-the-scan] Where does the gate stop the archive change of lab 1.4?

*The gate at work*

- merge: `seeded/4.2`: the archive change of lab 1.4
- ok: Install · Lint · Type check · Tests
- FAIL: Security scan: B602, a shell command; B105, a token
- not run: Dependency audit
- ok: after `fix/4.2`: all six steps pass

#### [day4#a-gate-not-a-report] A pipeline is a gate only when a red run blocks the merge

*Blocking the merge*

- **Required.** A required check must pass before any merge: a branch setting.
- **No way round.** No direct pushes to main, no step allowed to continue on error.
- **Out of the agent's reach.** Agents may not write `.github/*`; a person reviews pipeline changes.

> **Recap.** A flaky check fails by chance on unchanged code; ignored, it gets switched off, so fix or remove it within the week.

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

[Open the lab](https://sdaiaacademy.github.io/ae-204/labs/D4_2_build_pipeline_tests.html)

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

Course map: Day 4 of 4, session 3 of 4

#### [day4#the-legacy-parser] Every caller depends on a parser written for the English web form

*A migration*

- **The legacy parser.** Old rules. Venue, date and hour in both languages; hours, attendees and purpose in English only.
- **The model path.** Reads both languages, and makes its own mistakes (lab 2.2).

> **A switch-over day** moves every caller at once, with no small way back. Instead, a facade: one address in front of both paths.

#### [day4#strangler-fig] A strangler fig migration grows the new path around the old one, then retires the old

*Four steps*

1. **Facade** one address in front of both paths
2. **Shadow** shadow traffic: the new path runs on real requests, nobody sees it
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

*Both paths, one answer*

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

#### [day4#disagreement-is-not-a-verdict] Where the paths disagree, which one is wrong?

*Reading the disagreements*

- **English: the new path's mistakes.** Seven rows: dates written day first, "about 5" attendees, a missing venue. Validation (lab 2.2) catches all three.
- **Arabic: the old path's gap.** The legacy parser leaves hours and attendees empty and calls every purpose "other". Here the new path is right.

> A disagreement says the paths differ, not which one is wrong.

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

[Open the lab](https://sdaiaacademy.github.io/ae-204/labs/D4_3_shadow_new_extractor.html)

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

Course map: Day 4 of 4, session 4 of 4

#### [day4#ticket-0412] All 77 tests pass, and customers are being charged the wrong price

*A ticket arrives*

**Contact centre, ticket 0412:** Customer C-02 booked the padel court for an hour and a half. The quote shows SAR 90.00; at SAR 90.00 an hour it should be SAR 135.00. Whole hours are right. The September invoices were right.

> **Recap.** A regression: something that used to work has stopped working.

#### [day4#roll-back-or-fix-forward] Stop the harm: roll back to the last good release, or fix forward with a new one?

*Before any debugging*

|  | Roll back | Fix forward |
| --- | --- | --- |
| When | users harmed, cause unknown, a good release exists | cause known, fix small and tested, or rollback unsafe |
| Risk | good changes leave for a while | a rushed fix adds a second bug |

> **Ticket 0412:** SAR 45 short on every 90-minute padel booking, cause unknown. Roll back to v1.4.0.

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

*Then debug · search*

```bash
# file: terminal
git bisect start HEAD v1.4.0
git bisect run uv run pytest tests/test_regression_0412.py
git bisect reset
```

> **The cost grows slowly.** Eleven commits take three or four test runs; a thousand take about ten.

#### [day4#the-first-bad-commit] What did the first bad commit change?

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

#### [day4#the-agents-diagnosis] Asked for the commit, what did the agent do?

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

[Open the lab](https://sdaiaacademy.github.io/ae-204/labs/D4_4_locate_regression_tests.html)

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

*Day 5*

Take one of the three booking-assistant requests, or an approved open-source service. Measure it before and after under injected faults, report the results in your README, and defend it: eight minutes, then four of questions.
