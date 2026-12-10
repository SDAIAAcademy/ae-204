---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
deck: "day4"
day: 4
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/slides/day4.html"
---

# Software Engineering with Coding Agents

## Day 4: Integrate and deliver

The pipeline as the gate, a regression found by evidence, and the change explained

#### [day4#title] Integrate and deliver

*SDAIA Academy · Software Engineering with Coding Agents*

Day 4: The pipeline as the gate, a regression found by evidence, and the change explained

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-204

#### [day4#review-day-3] Which check would have caught it?

*Review of Day 3*

**Question:** An agent's pull request adds `requests==2.25.1`, a version with known vulnerabilities, to `requirements.txt`. The tests pass. Which check reports it?

- A. The test suite, with a higher mutation score
- B. The static security scan
- C. The dependency audit
- D. The type checker in strict mode

#### [day4#from-verified-to-delivered] A verified change is not yet a delivered one

*Where today sits in the cycle*

1. **Gate** the checks run on every change, and a red one blocks the merge
2. **Diagnose** when something breaks anyway, find the commit by evidence
3. **Explain** tell the maintainer what to read, and the users what changed
4. **Agree** write down how the team works with agents

> **Tomorrow:** one feature through the whole cycle, in a repository you choose at the end of today.

#### [day4#agenda] Integrate and deliver

*Today*

- **Session 1 · Continuous integration as the gate**: Pipeline stages, required checks and fast feedback: continuous integration as the gate for every change
- **Session 2 · Debugging a regression**: A test that reproduces, bisection over the history, and a diagnosis that rests on evidence
- **Session 3 · Explaining a change**: A pull request description and a change note a maintainer can act on in five minutes, and release notes
- **Session 4 · Team rules for agent use**: Autonomy levels, review tiers, what never goes to an agent, estimating agent work, and the capstone choice

### Session 1: Continuous integration as the gate

#### [day4#s1] Continuous integration as the gate

*Session 1*

- Write a pipeline with tests, type checks, a scan and an audit
- Order the stages so the first failure arrives fast
- Show the pipeline failing on a vulnerable change and passing after the fix

#### [day4#checks-nobody-has-to-remember] A pipeline runs the checks that people and agents skip under pressure

*Continuous integration*

- On Day 2 the context file said "run all four commands". The model ran one
- On Day 3 you ran the scan and the audit by hand, once, because a lab said so
- A pipeline runs the same commands on **every** change, on a clean machine, and records the result
- With required checks, a change that fails cannot be merged, whoever wrote it

- **Why it matters more with agents.** More pull requests, from an author that reports success readily. The pipeline is the one reviewer that reads every change in full and is never tired or persuaded.

#### [day4#anatomy-of-a-workflow] A workflow is a file in the repository: when to run, where, and which steps

*The workflow file*

```yaml
# file: .github/workflows/ci.yml
name: ci
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  checks:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v6
      - uses: astral-sh/setup-uv@v7
      - name: Install
        run: uv sync --locked
```

- **on:** every pull request, and pushes to main
- **permissions:** read only. The job needs nothing more
- **timeout:** a stuck job ends
- **uses:** a ready-made action. **run:** a command of yours
- **--locked:** install exactly the lock file, or fail

#### [day4#five-checks-five-problems] Five checks after the install, each for a kind of problem the others miss

*Pipeline stages*

| Step | Command | Stops | Met in |
| --- | --- | --- | --- |
| Lint | `uv run ruff check .` | leftovers, unused names | lab 2.2 |
| Type check | `uv run mypy` | calls that cannot work | lab 3.1 |
| Tests | `uv run pytest` | broken behaviour | every lab |
| Security scan | `uv run bandit -r src -q` | known insecure shapes | lab 3.4 |
| Dependency audit | `uv run pip-audit -r requirements.txt` | versions with advisories | lab 3.4 |

> **Not in the pipeline of every change:** mutation testing. It is slow, so it runs on the module a change touches, or on a schedule.

#### [day4#cheapest-check-first] Order the steps so that the first failure arrives fast

*Fast feedback*

| Item | Value |
| --- | --- |
| Lint | under 1 s |
| Type check | about 2 s |
| Tests | 2 to 5 s |
| Security scan | 1 to 2 s |
| Dependency audit | tens of seconds |

- **Cheap and likely to fail first.** A typing mistake should not wait for the audit
- The job stops at the first red step: later steps do not run
- The audit is slowest because it asks a database over the network
- A pipeline people wait ten minutes for gets bypassed

#### [day4#stopped-at-the-scan] The vulnerable change passes the tests and stops at the security scan

*The gate at work*

- merge: `seeded/4.1`: the archive feature, by an agent
- ok: Install · Lint · Type check
- ok: Tests
- FAIL: Security scan: B602, a shell command; B105, a token
- not run: Dependency audit
- merge: `fix/4.1`
- ok: all six steps: the pipeline passed

- **With tests only.** Green. The shell injection and the token would be on main.
- **With the gate.** Red in seconds, with the rule and the line, before any person spent time on it.

#### [day4#a-gate-not-a-report] A pipeline is a gate only when a red run blocks the merge

*Required checks*

- **Required checks.** A setting of the hosting service on the main branch: the named checks must pass before a merge. It is not in the workflow file.
- **No way round.** No direct pushes to main. No step marked to continue on error. Administrators included.
- **Out of the agent's reach.** The agent's write rules deny `.github/*`. A change to the pipeline is a high-tier change, by a person.

> **What goes wrong.** A check that fails "sometimes" gets ignored, then switched off. Fix or remove a flaky check within the week. Never leave it red.

#### [day4#check-pipeline-order] What is wrong with this pipeline?

*Checkpoint*

**Question:** A team's workflow runs on pull requests: install, tests, lint, type check, and a security scan marked `continue-on-error: true` "so that it does not block people". What is the most serious problem?

- A. The tests run before the cheaper lint and type checks
- B. The scan cannot stop a merge: its findings are a report nobody has to read
- C. There is no mutation testing step
- D. It runs on pull requests instead of on a nightly schedule

#### [day4#lab-4-1] A pipeline that stops a vulnerable change

Lab 4.1 · 25 min

Build a pipeline with tests, type checks, a security scan and a dependency audit.

[D4_1_build_pipeline_tests.html](https://sdaiaacademy.github.io/ae-204/labs/D4_1_build_pipeline_tests.html)

- [ ] Write the workflow file (10 min)
- [ ] Rehearse its steps on your machine; commit (4 min)
- [ ] Merge the seeded change; watch the pipeline fail (5 min)
- [ ] Merge the fix; watch it pass (4 min)
- [ ] Check (2 min)
- [ ] ✱ Stretch: Reorder the steps so the pipeline fails in the shortest time on the seeded change

### Session 2: Debugging a regression

#### [day4#s2] Debugging a regression

*Session 2*

- Write a test that reproduces a reported regression
- Find the first bad commit with bisection
- Compare a diagnosis by evidence with an agent's diagnosis

#### [day4#ticket-0412] All 77 tests pass, and a customer is being charged the wrong price

*A regression*

**Contact centre, ticket 0412:** Customer C-02 asked for the padel court for an hour and a half. The quote shows a hire of SAR 90.00. The court costs SAR 90.00 an hour, so it should be SAR 135.00. Quotes for whole hours are right. Finance says the September invoices were right. Nobody knows when this started.

- **A regression.** Something that worked and stopped working. Somewhere in the history is the commit that broke it.
- **Eleven commits since the last release.** Tidy-ups, documentation, two refactorings. None says "change the price".

#### [day4#reproduce-first] Turn the ticket into a failing test before you read any code

*Step 1 · reproduce*

```python
# file: tests/test_regression_0412.py
PADEL = seed.VENUES[4]  # V-05, SAR 90 an hour

def test_ninety_minutes_cost_ninety_minutes():
    morning = Slot(
        datetime(2026, 11, 10, 10, 0),
        datetime(2026, 11, 10, 11, 30))
    price = quote(PADEL,
                  CustomerKind.INDIVIDUAL,
                  morning, 4)
    assert price.base == 13500
```

- **It fails as the ticket says.** `assert 9000 == 13500`. One hour charged for an hour and a half.
- **What you now have.** A question a machine can answer for any commit: good or bad? And the regression test of the fix.

#### [day4#halve-the-history] Bisection halves the history until one commit is left

*Step 2 · bisect*

1. **Good** the release `v1.4.0`: the test passes
2. **Middle** git checks out the commit halfway and runs the test
3. **Halve** pass: the bug came later. Fail: it came earlier
4. **Bad** the first commit on which the test fails

```bash
# file: terminal
git bisect start HEAD v1.4.0
git bisect run uv run pytest \
    tests/test_regression_0412.py
git bisect reset
```

> **The cost grows slowly.** Eleven commits take three or four test runs. A thousand take about ten.

#### [day4#the-first-bad-commit] The first bad commit is a refactoring that named a variable

*Step 3 · read one commit*

```diff
// file: git show: Refactor quote: name the hours of the booking
-base = venue.hourly_rate * slot.minutes // 60
+hours = slot.minutes // 60
+base = venue.hourly_rate * hours
```

- Before: multiply, then divide. 9000 × 90 // 60 = 13500
- After: divide, then multiply. 90 // 60 = **1**, and 9000 × 1 = 9000
- Whole hours give the same result both ways. Every pricing test used whole hours
- You read **three lines**, not eleven commits

> **A property would have found it.** "The hire is the hourly rate times the minutes, divided by 60" fails on the first half-hour slot Hypothesis tries.

#### [day4#the-agents-diagnosis] Asked to find the commit, the agent reads the log and names the newest one

*Then, the agent*

- task: Ticket 0412: find the commit that introduced the bug.
- 1 to 3: read the ticket, search `hourly_rate`, read `quote`
- 4: `run("git log --oneline -3 -- src/hajz/pricing.py")`
- final: The newest commit that touches the calculation is "Split the peak surcharge calculation". It is the most likely cause. I suggest reverting it.

- **Wrong commit.** That commit changes no price. Reverting it leaves the ticket open and removes good work.
- **No test was run.** Four tool calls, all reading. "Most likely" is the only evidence.

#### [day4#evidence-or-plausibility] A diagnosis is worth the evidence under it, whoever made it

*Comparing two diagnoses*

|  | Yours | The agent's |
| --- | --- | --- |
| Rests on | a test that fails on one side of a commit and passes on the other | which commit is the most recent |
| Can be checked by | anyone, with one command | nobody, without doing the work again |
| If acted on | a one-line fix and a regression test | a revert that fixes nothing |

> **Ask for evidence, not for an answer.** "Here is a failing test and a good tag. Bisect, and show the output."

> **You can only ask for what you know exists.** That is why the first attempt is yours.

#### [day4#check-bisect] What comes first?

*Checkpoint*

**Question:** A report generated by the service has shown a wrong total "since some time last month". There are 60 commits since the last release, and all tests pass. What do you do first?

- A. Read the 60 commits from the newest to the oldest
- B. Ask an agent which commit is the likely cause and revert it
- C. Start git bisect between the release and the tip
- D. Write a test that fails with the wrong total today

#### [day4#lab-4-2] Bisect a regression, then ask the agent

Lab 4.2 · 25 min

Locate a regression with tests and bisection first, then compare your diagnosis with the agent's.

[D4_2_locate_regression_tests.html](https://sdaiaacademy.github.io/ae-204/labs/D4_2_locate_regression_tests.html)

- [ ] Reproduce the ticket with a failing test (6 min)
- [ ] Bisect to the first bad commit (6 min)
- [ ] Write your diagnosis (4 min)
- [ ] Ask the agent; compare the two (5 min)
- [ ] Fix, check and commit (4 min)
- [ ] ✱ Stretch: With a hosted model, give the agent your failing test and ask it to bisect; compare again

### Session 3: Explaining a change

#### [day4#s3] Explaining a change

*Session 3*

- Write a pull request description a maintainer can review in five minutes
- State how a change was verified and what was not tested
- Write a change note for the people who use the service

#### [day4#the-reviewer-has-five-minutes] The maintainer has five minutes and has never seen your transcript

*Explaining a change*

- You spent a day with the specification, the plan and four agent runs. The maintainer gets a diff of 150 lines
- The description is what turns that diff into something he can **decide on**
- It answers, in order: what is this, why, where do I look, how do you know, what could go wrong
- In a year it is the first thing read about this code

- **What agents write unasked.** A long, confident summary of every file, with "all tests pass" and no word on what was not tested. It reads well and helps nobody decide.

#### [day4#five-sections] Five sections, each answering a question the reviewer has

*The pull request description*

| Section | Answers | For the reschedule feature |
| --- | --- | --- |
| **What** | What changes for a caller? | a route moves a booking; price and deposit follow the new slot |
| **Why** | Who asked, and where is it specified? | The product owner's request; `specs/reschedule.md`, five criteria |
| **How to review** | What do I read, in which order? | the rule, the service, the store, the route |
| **How it was verified** | How do you know? What do you not know? | 89 passed, 12 new; two customers at once: not tested |
| **Risk** | How careful must I be? How do I undo it? | high tier: it changes a total; revert four commits |

#### [day4#tell-them-where-to-look] Tell the reviewer where the decision is, and what to check it against

*How to review*

- **In the order the files were touched.** "Updated api.py, audit.py, policy.py, service.py, store.py, validation.py and three test files to support rescheduling."
- **In the order to read them.** "1 · `policy.py`, `check_reschedule`, 11 lines: the three refusals. Read it against AC3 and AC4.
  2 · `service.py`, `reschedule`: the only place a booking is moved. Check that its own slot is skipped (AC2)."

- Start where the rule is. The rest follows from it
- Name the function and its size: the reviewer plans five minutes
- Tie each stop to a criterion: the review becomes a comparison

#### [day4#say-what-was-not-tested] State the commands, the results, and what was not tested

*How it was verified*

```markdown
<!-- file: docs/pr-reschedule.md -->
## How it was verified

- `uv run pytest`: 89 passed (77 before;
  4 policy, 5 service, 3 API tests new).
- `uv run ruff check .` and `uv run mypy`:
  clean.
- Each plan step has its own check in
  plans/reschedule.md; all four pass.
- Not tested: two customers moving into
  the same slot at the same moment.
```

- **Commands** the reviewer can run, not "tested thoroughly"
- **Numbers** you saw today, not ones you remember
- **The gap**, named. A reviewer trusts the rest more for it
- The pipeline will run the same commands. The description says what its green does not cover

#### [day4#what-the-agent-wrote] Say what the agent wrote, how it was reviewed, and what you rejected

*Saying what an agent wrote*

Prompt for Pull request description:

```text
Sanad wrote the code and the tests of steps 1 to 3, one step per run, each reviewed before the next. In step 2 it also removed the started check of cancel; that hunk was rejected. I own every line.
```

- The reviewer learns where an author's attention was thinner, and where it was not
- A rejected hunk is evidence of review, and a hint: this agent pushes at that check
- Ownership is stated by a person. An agent is not accountable for a merge

What · How reviewed · What was rejected · Who owns it

#### [day4#the-change-note] The change note is for the people who use the service, in their words

*Change notes and release notes*

- **Written for developers.** "Adds POST /bookings/\<id>/reschedule and `check_reschedule` in the policy module; `Store.move_booking` updates the slot."
- **Written for the venue staff.** "Customers can move a booking to another time at the same venue. A booking can be moved twice, and not in the last 24 hours before it starts. The price follows the new slot. Staff no longer need to cancel and rebook."

- What a person can now do, and the limits they will meet
- One entry per change, under "Unreleased", in `CHANGELOG.md`
- **Release notes** are these entries, collected and ordered when a version ships

#### [day4#check-description] Which sentence helps the reviewer most?

*Checkpoint*

**Question:** Four candidate sentences for the "How it was verified" section of a pull request. Which one do you keep?

- A. The change was tested thoroughly and works as expected
- B. The agent confirmed that all acceptance criteria are met
- C. `uv run pytest`: 89 passed, 12 new. Not tested: two moves into one slot at once
- D. Significant time was spent reviewing every file of the change

#### [day4#lab-4-3] A pull request description and a change note

Lab 4.3 · 25 min

Write a pull request description and a change note a maintainer can review in five minutes.

[D4_3_write_pull_request.html](https://sdaiaacademy.github.io/ae-204/labs/D4_3_write_pull_request.html)

- [ ] Read the branch: commits, diff size, test results (5 min)
- [ ] Write the description in five sections (12 min)
- [ ] Write the change note (4 min)
- [ ] Check and commit (4 min)
- [ ] ✱ Stretch: Swap with a neighbour: can they say what to read first, in one minute?

### Session 4: Team rules for agent use

#### [day4#s4] Team rules for agent use

*Session 4*

- Draft team rules that set autonomy levels and review tiers
- State which data and decisions never go to an agent or a hosted model
- Choose a capstone feature and draft its first criteria

#### [day4#five-incidents] Five incidents in one quarter, and you have met them all this week

*Why rules*

| What happened at Sahat | Met in | What was missing |
| --- | --- | --- |
| An agent changed a failing test to match the bug | lab 1.1 | a rule on changed tests |
| An agent followed a hidden instruction and read `.env` | lab 2.3 | a place to work, and limits |
| A pull request carried a key and a vulnerable dependency | lab 3.3 | a required pipeline |
| Forty customer records pasted into a hosted assistant | new | a rule on data |
| "Tidy the pricing module" changed a price | lab 4.2 | proof for "no change in behaviour" |

> **The fourth was a person, not an agent.** Rules cover how people use these tools too.

#### [day4#autonomy-by-kind-of-work] The team sets the level by the kind of work, not by who is asking

*Autonomy levels*

| Level | The agent may | Used for | A person |
| --- | --- | --- | --- |
| **0 · Off** | nothing | supervised checks; the first attempt at a diagnosis | does the work |
| **1 · Suggest** | read and propose a diff | money rules, auth, the high tier | applies each change |
| **2 · Step** | edit and run allowed commands, one plan step per run | features with a specification and a plan | reviews every step |
| **3 · Task** | carry a low-tier task to a pull request | documentation, test names | reviews the pull request |

> **At every level.** An agent never merges, never pushes to main and never changes its own permissions.

#### [day4#tiers-and-the-required-pipeline] Review tiers and a required pipeline, with three rules the incidents taught

*Review tiers*

| Tier | Review |
| --- | --- |
| **Low** | one reader |
| **Medium** | the diff, the tests and the gates |
| **High** | every line, by a second person, with the checklist |

- An existing test changed by an agent is **a finding until explained**
- "No change in behaviour" is proved by tests on both sides of each boundary
- The pipeline is **required** on every pull request: tests, types, scan, audit

> **Level and tier fit together.** The higher the tier a task will touch, the lower the autonomy it starts with.

#### [day4#what-never-goes-to-an-agent] Four things stay with people and inside the organisation

*What never goes to an agent or a hosted model*

- **Secrets.** Keys, tokens, passwords, the content of `.env`. Denied by permission, not by promise.
- **Personal data.** Customers' names with phone numbers, booking histories. The labs use synthetic data, and so does the team.
- **Classified data.** Nothing above the level the organisation's data office allows for hosted services. Unknown level: not allowed.
- **Decisions.** A price or refund rule. A merge. A release. An agent proposes. A named person decides.

> **The national frame.** The Data Classification Policy has four levels: Top Secret, Secret, Restricted and Public. Which of them may reach a hosted model is your organisation's decision, not the developer's.

#### [day4#record-and-accountability] Every agent change has a named person who reviewed it and owns it

*Record and accountability*

- **In the commit.** The message says an agent wrote it and names the person who reviewed it. That person owns the change.
- **With the pull request.** The transcript of each run is kept. The description says what the agent wrote and what was rejected.
- **For the rules themselves.** An owner, a review every quarter with that quarter's incidents, and a place in the repository.

> **The sentence of the week, as a rule.** The agent writes. A named person owns every merged line.

#### [day4#estimating-for-the-team] Plan the team's week by review capacity, not by how fast agents write

*Estimating agent work*

- Count plan steps and give each one a review, as on Day 1
- High-tier steps need a **second person's** time. Book it before the work starts
- Work in progress is limited by open reviews, not by open agent runs
- Keep your own numbers: steps delegated, hunks rejected, findings per tier. They replace guesses

- **What goes wrong.** Ten agents produce ten pull requests by noon. Two people can review three of them properly by evening. The other seven wait, or are merged on trust.

#### [day4#choose-the-capstone] The capstone: one feature through the whole cycle, in a repository you choose now

*Tomorrow*

| Repository | What it is |
| --- | --- |
| **Hajz** | the booking service of the labs |
| **Mawqif** | parking permits for venue visitors |
| **Dawr** | queue tickets for the service counter |
| An open-source project | an issue agreed with your trainer |

| Item | Value |
| --- | --- |
| Specification and plan | 20 |
| Agent configuration | 15 |
| Tests and mutation score | 25 |
| Review and security | 20 |
| Pipeline and change note | 20 |

> **Choose small.** Two or three modules, one boundary worth a property. Each repository has three requests in the product owner's words.

#### [day4#check-team-rule] Which line belongs in the team's rules?

*Checkpoint*

**Question:** Four proposals for the section "what never goes to an agent or a hosted model". Which one can a colleague follow, and be shown the line when they do not?

- A. Customer names with phone numbers are never pasted into a hosted assistant; use the seed data
- B. We handle data responsibly when we use AI tools
- C. No data of any kind may be given to an agent
- D. Developers judge case by case what is sensitive

#### [day4#lab-4-4] The team's agent-use rules

Lab 4.4 · 25 min

Draft the team's agent-use rules: autonomy levels, review tiers and what never goes to an agent, then choose the capstone feature.

[D4_4_draft_team_s.html](https://sdaiaacademy.github.io/ae-204/labs/D4_4_draft_team_s.html)

- [ ] Read the quarter's five incidents (3 min)
- [ ] Draft autonomy levels and review tiers (8 min)
- [ ] Write what never goes to an agent; how changes are recorded (6 min)
- [ ] Choose the capstone feature; draft three criteria (6 min)
- [ ] Check (2 min)
- [ ] ✱ Stretch: For each incident, name the one rule that would have prevented it

#### [day4#wrap-up] Three things to keep

*Day 4 · wrap-up*

- **Make the checks a gate.** Every check of the week, on every change, required for a merge, and out of the agent's reach.
- **Evidence before answers.** Reproduce, then bisect, then read. Ask an agent for evidence you could have produced. Say what you verified and what you did not.
- **Write the rules down.** Autonomy by kind of work, review by tier, data that never leaves, and a named person for every merged line.

#### [day4#next] Capstone: one feature, the whole cycle, defended live

*Next*

Bring your choice and your three draft criteria. Create a public repository for your work this evening if you can, so that the pipeline has somewhere to run. You will present for eight minutes and answer questions for four.
