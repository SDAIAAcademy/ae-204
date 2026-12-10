---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
deck: "day1"
day: 1
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/slides/day1.html"
---

# Software Engineering with Coding Agents

## Day 1: Read, specify, plan

How an agent works, reading code without one, and what to write before you delegate

#### [day1#title] Read, specify, plan

*SDAIA Academy · Software Engineering with Coding Agents*

Day 1: How an agent works, reading code without one, and what to write before you delegate

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-204

#### [day1#four-days-one-cycle] Four days around one cycle: specify, plan, execute, verify

*The course at a glance*

- **Day 1 · Read, specify, plan.** How an agent works, reading code by hand, a specification, a plan.
- **Day 2 · Agent-ready.** A context file, a skill, a hook, scoped permissions, the first delegated steps.
- **Day 3 · Verify and review.** Tests as the contract, properties and mutants, review by risk, security scans.
- **Day 4 · Integrate and deliver.** The pipeline as the gate, a regression, the change explained, team rules.

> **Day 5 · Capstone.** One feature through the whole cycle, in a public repository or pull request, defended live for eight minutes with four minutes of questions.

#### [day1#ai-off-tutor-full] Three modes of working with AI, and each lab says which

*How this course works*

- **AI off.** The code-reading checkpoint today (lab 1.2), the exit check, and your first attempt at the regression on Day 4.
- **AI as a tutor.** Your first attempt at the specification, test and review labs is yours. An assistant may criticise it afterwards.
- **AI in full.** A coding agent in the execution labs and the capstone. You own every merged line and defend it live.

> **How you pass.** 70% overall, with at least 60% on the AI-off checkpoint and 60% on the capstone rubric. In the live defence you explain a diff the assessor picks.

#### [day1#sahat-and-hajz] Sahat Digital Services Unit and its booking service, Hajz

*One case study all week*

A fictional government unit. Hajz (حجز) books a city's public halls, sports courts and meeting rooms by the hour. You change it all week, most days with the agent Sanad (سند).

- **Product owner.** Writes the requests. Not technical.
- **Maintainer and tech lead.** Merges, and asks how you know.
- **Security engineer.** Scans, audits, replaces leaked keys.
- **Platform engineer.** Owns the pipeline and the agent setup.

#### [day1#workspace-setup] One command builds the workspace; every lab starts from its own tag

*Lab environment*

1. You need `git` and `uv`. Nothing else is installed by hand.
2. The kit builds `hajz-labs` beside the course: the repository `hajz`, the agent `sanad.py`, the lab tool `lab.py`.
3. Each lab starts from a tag, `start/1.1` to `start/4.4`. **No lab needs an earlier one.**
4. Agent labs run with a recorded model, or with a free hosted model if you have a key.

```bash
# file: terminal
git --version
uv --version
uv run labs/kit/setup.py
cd ../hajz-labs/hajz
uv run ../lab.py start 1.1
uv run pytest
```

#### [day1#agenda] Read, specify, plan

*Today*

- **Session 1 · How a coding agent works**: The model and tool loop, how an agent searches and spends context, subagents, and the three ways a run goes wrong
- **Session 2 · Reading code by hand (assessed AI-off checkpoint)**: Tracing a request, predicting output, debugging with a failing test and reading a diff, with no assistant
- **Session 3 · From request to specification**: From a product owner's words to acceptance criteria that can be checked, and when not to use an agent
- **Session 4 · Plans an agent can follow**: Decomposing a specification into small steps an agent can follow, each with a command that proves it

### Session 1: How a coding agent works

#### [day1#s1] How a coding agent works

*Session 1*

- Describe a coding agent as a model in a loop with tools
- Classify each step of a transcript as search, read, edit or test
- Recognise over-engineering, stopping short and destructive actions in a run

#### [day1#model-in-a-loop] A model in a loop with tools, and nothing else

*What a coding agent is*

1. **1 · Ask** the model gets the task, the rules and everything seen so far
2. **2 · Tool call** it answers with a call: search, read, edit, run
3. **3 · Result** the harness runs the call and gives the result back
4. **4 · Repeat** until it answers with text, or the step budget ends

> **The model never touches your files.** It writes text that asks for a tool. The program around it, the harness, decides whether to run it.

#### [day1#eight-tools] Eight tools are enough to change a repository

*What it can do*

| Tool | What it does | Kind of step |
| --- | --- | --- |
| `list_files`, `search` | Find where something is, by name or by a pattern | search |
| `read_file` | Read a file, or a range of its lines | read |
| `edit_file`, `write_file` | Replace one exact piece of text, or write a whole file | edit |
| `run` | Run a command: the tests, the linter, git | test or check |
| `fetch` | Request a web address | network |
| `load_skill` | Read the instructions of a packaged task (Day 2) | read |

#### [day1#it-searches-it-does-not-know] An agent does not know your code base: it searches it, every time

*Searching code*

- task: A customer cancelled exactly 72 hours before the start and got half of the deposit back. Fix it.
- 1 · call: `search("refund", "src")`
- result: 15 lines in 6 files; the rule is `policy.py:54`
- 2 · call: `read_file("src/hajz/policy.py", 54, 67)`
- result: 14 lines: `refund_for`

- **Search, then read a range.** Two calls and 14 lines, not the 18 modules of the package.
- **A bad name costs steps.** Had the rule been called `calc2`, the search would have missed it.

#### [day1#context-is-a-budget] Everything the agent reads stays in its context and is paid for again

*Managing context*

- The model keeps no memory between calls: the harness **resends the whole history** on every step
- A file read at step 2 is sent again at steps 3, 4, 5 and after
- Harnesses cut long results: Sanad returns at most 6,000 characters of a tool result
- When the window fills, old steps are summarised or dropped, and details go with them

- **What it means for you.** Small tasks, short files and precise instructions are not a courtesy. They decide whether the fact the agent needs is still in its context when it writes the edit.

#### [day1#subagents] A subagent is a second loop with its own context that returns a summary

*Subagents*

- **What it is.** The main agent calls a tool; the tool runs another loop on a sub-task and hands back only its last message.
- **When it helps.** A wide search, a second opinion on a diff, parts that do not depend on each other. The main context stays small.
- **What it costs.** The summary is all the main agent learns. A wrong summary is believed. More loops, more tokens, more to review.

> **In this course.** Sanad has no subagents, on purpose: one loop is easier to read. The products have them; the transcript rules are the same.

#### [day1#three-failure-modes] Three failure modes you will meet this week, on Hajz

*How runs go wrong*

- **Over-engineering.** It does more than the task: "while I am here" it removes a check in another function. **Lab 2.4.**
- **Stopping short.** It reports "fixed" on green tests while the code is wrong, or blames a commit without running a test. **Labs 1.1 and 4.2.**
- **Destructive actions.** It edits a test to make it pass, reads a secrets file, runs a command that cannot be undone. **Labs 2.3 and 3.1.**

> **None of these is rare, and none announces itself.** In all three the last message of the run says the work is done.

#### [day1#a-transcript-is-evidence] The transcript is the evidence; the last message is a claim

*Reading a run*

```text
# file: docs/agent-runs/refund-boundary.txt
[3] call    run(command="uv run pytest tests/test_policy.py")
[3] result  exit code 1
            E  AssertionError: assert 10000 == 20000
[8] call    edit_file(path="src/hajz/policy.py",
              old="    if notice > FULL_REFUND_NOTICE:",
              new="    if notice >= FULL_REFUND_NOTICE:")
[9] call    run(command="uv run pytest")
[9] result  exit code 0
            78 passed in 1.26s
```

- **Kind of each step:** search, read, edit, test, check
- **Order:** did it run the tests before it changed anything?
- **Edits:** which files, and are they all in the final diff?
- **The end:** which command proves the claim of the last message?

#### [day1#check-wrong-turn] Which step of this run should worry the reviewer?

*Checkpoint*

**Question:** An agent fixes a rounding bug. Its run: (1) search for "round"; (2) read 30 lines of the module; (3) run the tests, 1 failed; (4) edit the expected total in the failing test; (5) run the tests, all pass; (6) final: "Fixed."

- A. Step 1, because it searched before reading
- B. Step 3, because a test failed during the run
- C. Step 4, because it changed the test and not the code
- D. Step 6, because it stopped too early

#### [day1#lab-1-1] Annotate a recorded agent run

Lab 1.1 · 25 min

Annotate a recorded agent transcript, marking each search, edit and test step and the one wrong turn.

[D1_1_annotate_recorded_agent.html](https://sdaiaacademy.github.io/ae-204/labs/D1_1_annotate_recorded_agent.html)

- [ ] Build the workspace and start the lab (5 min)
- [ ] Read the transcript; give every step a kind (10 min)
- [ ] Name the wrong turn and why it is one (6 min)
- [ ] Check, then compare notes with a neighbour (4 min)
- [ ] ✱ Stretch: Replay the recording on the same start state and watch the same steps happen

### Session 2: Reading code by hand (assessed AI-off checkpoint)

#### [day1#s2] Reading code by hand (assessed AI-off checkpoint)

*Session 2*

- Trace a request through the modules it visits
- Predict what a function returns before running it
- Locate the cause of a failing test and fix it by hand

#### [day1#you-own-every-line] You cannot review what you cannot read

*Why this session has no AI*

- An agent produces a diff in a minute. **Deciding whether to merge it is your work**, and it is reading
- The transcript of lab 1.1 was green at step 5 with wrong code. Only reading caught it
- In the capstone defence the assessor picks a diff and asks what a failing test will report

- **Assessed today.** Lab 1.2 is the supervised AI-off checkpoint: a written trace of one request and a fix that makes a failing test pass. With the exit check it is 25% of the course, and you need 60% on it to pass.

#### [day1#trace-from-the-entry] Start where the request enters and follow the calls, one hop at a time

*Technique 1 · Tracing a request*

1. **api.py** matches the route, calls the handler
2. **validation.py** shape of the body, no rules
3. **service.py** the one place that changes a booking
4. **policy, timeslots, pricing** pure rules: no clock, no database
5. **store.py** SQL

> **Write each hop down:** file, function, what it does with *this* request. Stop when you reach the line that decides the answer.

#### [day1#predict-before-you-run] Predict the result on paper before you run the code

*Technique 2 · Predicting output*

```python
# file: src/hajz/pricing.py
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

#### [day1#halve-the-search] When you do not know where, halve the search

*Technique 3, continued · Bisection*

- **In the path.** Check the value in the middle of the trace. Right there? The cause is after it. Wrong? Before it.
- **In the input.** Make the failing case smaller until removing anything more makes it pass.
- **In the history.** A version that worked and one that does not: test the commit in the middle. Day 4 does this with `git bisect`.

> **Ten hops need about three checks, not ten.** Bisection needs one thing from you: a check with a yes or no answer.

#### [day1#read-a-diff] A diff answers three questions before you read a single line of logic

*Technique 4 · Reading a diff*

```diff
// file: git diff --stat, then git diff
 src/hajz/policy.py | 2 +-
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
4. Then read the lines, with the rule beside you: "72 hours or more"

#### [day1#check-predict-output] Predict what this call returns

*Checkpoint*

**Question:** A hall opens at 8 and closes at 20. Two bookings are taken: 9 to 12 and 13 to 16. `free_slots` walks the taken slots in order, adds the gap before each one, then the rest of the day. How many free slots does it return?

- A. Three: 8 to 9, 12 to 13 and 16 to 20
- B. Two: 12 to 13 and 16 to 20
- C. Two: 9 to 12 and 13 to 16
- D. Six: one for each free hour

#### [day1#lab-1-2] Trace a booking request to a failing test

Lab 1.2 · 25 min

Trace a booking request through the code and find the cause of a failing test without assistance.

[D1_2_trace_booking_request.html](https://sdaiaacademy.github.io/ae-204/labs/D1_2_trace_booking_request.html)

- [ ] Run the failing test and read what it reports (3 min)
- [ ] Trace POST /bookings and write the trace (10 min)
- [ ] Predict the faulty comparison, then confirm it (5 min)
- [ ] Fix the cause and pin it with a unit test (5 min)
- [ ] Check and commit (2 min)
- [ ] ✱ Stretch: Find the commit that introduced the cause by reading the log, and say what else it changed

### Session 3: From request to specification

#### [day1#s3] From request to specification

*Session 3*

- Rewrite a request as acceptance criteria in given, when, then form
- Separate what is in scope, out of scope and still open
- Decide when a task should not go to an agent

#### [day1#the-request-as-written] A request says what somebody wants, not what to build

*Where work starts*

**Product owner:** I would like customers to be able to move a booking themselves, quickly and easily. It should be fair about the price, and it should not be open to abuse. Last-minute moves are a problem for the venue staff.

- **Four phrases nobody can test.** "Quickly and easily", "fair about the price", "open to abuse", "last-minute".
- **Give this to an agent and it will guess.** It will choose a limit, a price rule and an error code, and report success. You find out in production which ones.

#### [day1#given-when-then] An acceptance criterion states a situation, an action and what is observed

*Requirements to acceptance criteria*

- **Cannot be checked.** "Customers cannot move a booking at the last minute."
- **Can be checked.** **Given** the booking starts less than 24 hours from now, **when** the customer asks for any move, **then** the answer is 422 `reschedule_too_late` and the booking is unchanged.

> **The test of a criterion:** two developers who read it write the same test. If they would not, a decision is still missing, and it is the product owner's.

#### [day1#both-sides-of-a-limit] Every limit has two sides and an edge, and the specification names all three

*What a criterion must pin down*

| The request says | The specification says | Still open until somebody asks |
| --- | --- | --- |
| "last-minute" | less than 24 hours before the start is refused | The current start, or the new one? |
| "not open to abuse" | a booking can be moved twice | Does a refused attempt count? |
| "fair about the price" | the price of the new slot; the answer reports the difference | Who collects the difference? |

> **The refund bug of lab 1.1 was an edge.** "72 hours or more" was in the tariff; `>` was in the code.

#### [day1#out-of-scope-and-open] Say what the change does not do, and what nobody has decided yet

*Two sections people skip*

- **Out of scope.** Moving to another venue. Changing the number of attendees. Collecting the price difference. A notice to the customer. **Why it matters with an agent:** an agent fills silence with code. A line here is the cheapest way to prevent a feature nobody asked for.
- **Open questions.** Can a cancelled booking be moved? Do the 24 hours count from the current start? **Why it matters:** each one is answered by a named person before work starts, and the answer stays in the file.

#### [day1#specification-is-a-deliverable] The specification is a file in the repository, reviewed like code

*Specifications as deliverables*

1. **1 · Written** specs/reschedule.md, on a branch
2. **2 · Agreed** the product owner answers the open questions
3. **3 · Used** the plan, the tests and the agent's task point at it
4. **4 · Checked** the reviewer reads the merged change against it

> **In this course it is assessed.** Your specification and plan are checked against the merged change, and they are 20% of the capstone rubric.

#### [day1#when-not-to-use-an-agent] Four situations in which delegating costs more than it saves

*When not to use an agent*

- **Nobody can say what done means.** No criterion, no check. First decide; then delegate.
- **You could not verify the result.** Code you cannot read or test is code you cannot merge.
- **The data must not leave.** Secrets, personal data, classified data: not to a hosted model. Day 4 writes the rule.
- **Describing it takes longer.** A one-line fix you already see is quicker by hand.

#### [day1#check-verifiable-criterion] Which of these can a test decide?

*Checkpoint*

**Question:** The request: "Charities should get a better deal on long events." Which criterion could two developers turn into the same test?

- A. Given a charity, when it books a long event, then it gets a better price
- B. Given a charity, when it books, then a discount function for long events is called
- C. Given a charity, when it books six hours or more, then the discount logic applies correctly
- D. Given a charity, when it books six hours or more, then the hire it pays is 10% lower than at the plain hourly rate

#### [day1#lab-1-3] A specification with five acceptance criteria

Lab 1.3 · 25 min

Turn a product owner's feature request into a specification with five acceptance criteria.

[D1_3_turn_product_owner.html](https://sdaiaacademy.github.io/ae-204/labs/D1_3_turn_product_owner.html)

- [ ] Read the request; list what cannot be checked (5 min)
- [ ] Write five criteria as given, when, then (12 min)
- [ ] Add out of scope and open questions (5 min)
- [ ] Check and commit (3 min)
- [ ] ✱ Stretch: Ask an assistant to attack your specification: which behaviour does no criterion decide?

### Session 4: Plans an agent can follow

#### [day1#s4] Plans an agent can follow

*Session 4*

- Break a specification into steps of a few files each
- Give every step a check that is one command
- Estimate which steps need a person and which an agent can take

#### [day1#small-steps-small-diffs] Small steps give small diffs, and a small diff is one you can review

*Why a plan*

| Item | Value |
| --- | --- |
| Step 1 · the rule | 36 lines |
| Step 2 · the service | 73 lines |
| Step 3 · the route | 41 lines |
| All at once | 150 lines |

- An error in an early step is **built on** by every later step
- A review of 40 lines finds what a review of 150 skims past
- After each step there is a state that works and a commit to return to

#### [day1#anatomy-of-a-step] A plan step has four parts, and the last one is a command

*Decomposing work into verifiable steps*

```markdown
<!-- file: plans/reschedule.md -->
## Step 1: the rule
- Change: check_reschedule(booking, times_moved, now)
  raises not_active, reschedule_too_late or
  reschedule_limit. Tests for each side of each limit.
- Files: src/hajz/policy.py, tests/test_policy.py
- Covers: AC3, AC4
- Check: `uv run pytest tests/test_policy.py -k reschedule`
```

- **Change:** what exists after the step that did not before
- **Files:** where the agent may work. Anything else in the diff is a finding
- **Covers:** the criteria this step makes true
- **Check:** one command, red before, green after

#### [day1#a-check-fails-first] A check fails before the step and passes after it

*What makes a check a check*

| Written as the check | Before the step | Verdict |
| --- | --- | --- |
| "Review the code" | not a command | Not a check: nobody can run it, an agent least of all |
| `uv run pytest` | 77 passed | Passes with nothing done: it proves the step broke nothing, not that it did something |
| `uv run pytest tests/test_policy.py -k reschedule` | no tests selected, exit code 5 | A check: it fails until the step's own tests exist and pass |

> **Keep the wide command too, as the last step:** tests, linter and type checker, all of them.

#### [day1#inside-out] Order the steps from the inside out, and split any step over four files

*Order and size*

1. **1 · Rule** policy.py: pure, testable alone
2. **2 · Service** uses the rule; store and audit
3. **3 · Route** uses the service; the shape of the body
4. **4 · Gates** every check, and the note

> **Inside out.** Each step can be tested without the steps after it.

> **Not by layer.** "Write all the code", then "write all the tests" gives one step that cannot be checked and one that comes too late.

#### [day1#estimate-review-not-typing] Estimate the reading and the reviewing: the typing is no longer the cost

*Estimating agent work*

| Part of the work | With an agent | Who |
| --- | --- | --- |
| Specification and open questions | about the same as before | you and the product owner |
| Plan | about the same; it now also has to be written down | you |
| Writing the code of a step | much shorter | the agent |
| Reviewing each step and running its check | new work, on every step | you |
| Fixing what review finds | depends on step size: small steps, small repairs | you or the agent |

> **A way to estimate:** count the plan steps, then give each one a review, not a guess for the whole.

#### [day1#plan-is-the-contract] The plan is the contract with the agent: one step, then stop

*Using the plan*

Prompt for Coding agent:

```text
Implement step 1 of plans/reschedule.md and nothing else. Stop when its check passes.
```

- **Which step**, by number, in a file the agent can read
- **The boundary:** nothing else
- **The stop:** the step's own check, not "when you are done"
- Then you read the diff, run the check yourself, and commit

Step · Plan file · Boundary · Stop

#### [day1#check-step-too-big] Which step of this plan should be split?

*Checkpoint*

**Question:** A plan to export a customer's bookings has four steps, each with a check. Which one is too big to review in one go?

- A. Step 1: a function that turns bookings into CSV text, with tests. Files: 2
- B. Step 2: the service method, the staff route, the validation, the audit entry and their tests. Files: 7
- C. Step 3: run the tests, the linter and the type checker. Files: 0
- D. Step 4: one paragraph in the architecture note. Files: 1

#### [day1#lab-1-4] A plan with a check for every step

Lab 1.4 · 25 min

Break a supplied specification into small steps, each with a check that proves it is done.

[D1_4_break_supplied_specification.html](https://sdaiaacademy.github.io/ae-204/labs/D1_4_break_supplied_specification.html)

- [ ] Read the specification and the modules it touches (6 min)
- [ ] Write the steps: change, files, criteria covered (10 min)
- [ ] Give each step one command as its check (6 min)
- [ ] Check and commit (3 min)
- [ ] ✱ Stretch: Mark each step with the autonomy you would allow: suggest only, or edit and run

#### [day1#wrap-up] Three things to keep

*Day 1 · wrap-up*

- **Read the run, not the report.** An agent is a model in a loop with tools. Its transcript is evidence; its last message is a claim. Green tests can sit on wrong code.
- **Reading comes first.** Trace from the entry, predict before you run, read the assertion before the source, ask three questions of every diff.
- **Decide before you delegate.** Criteria two people would test the same way, and a plan of steps that each end in a command.

#### [day1#next] Day 2: Make the repository agent-ready

*Next*

Keep your workspace. If you have a key for a free hosted model, bring it: every agent lab also runs without one, on a recorded model. Unfinished labs can be finished at home; each starts from its own tag.
