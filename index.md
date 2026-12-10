---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/index.html"
---

# Software Engineering with Coding Agents

هندسة البرمجيات باستخدام وكلاء البرمجة

AI Engineering Track · 4 teaching days + capstone day · 26 hours · Level 200

Direct a coding agent through specify, plan, execute and verify, and stay accountable for every merged line

Participants build and change software by directing coding agents while staying accountable for every merged line. On the booking-service repository of a fictional government digital-services unit, they read and debug code by hand, write a specification and a plan before delegating, make the repository agent-ready with a short context file, a skill and test commands, run an agent with scoped permissions in an isolated worktree, review its changes by risk, add property-based and mutation tests, scan generated code and dependencies for vulnerabilities, and gate everything in continuous integration. One assessed checkpoint is done without AI.

**Who it is for:** Practitioners. Graduates and early-career developers who have completed the FN courses or passed the placement test, and software engineers moving into AI work.

**Format:** Intensive: 4 teaching days of four sessions and a capstone day, with guided pre-work and a tracked follow-up task

## The case study

**Sahat Digital Services Unit.** Sahat Digital Services Unit is a fictional government unit that runs Hajz, the venue-booking service for a city's public halls, sports courts and meeting rooms: a Python code base with pricing, refund and booking rules, seeded defects, a vulnerable dependency and a stale README. Every lab changes Hajz from its own tagged branch, most of them with Sanad, a small open coding agent shipped with the course; all data is synthetic and every commit id is the same on every machine.

## The course

### Day 1: Read, specify, plan

Slides: https://sdaiaacademy.github.io/ae-204/slides/day1.md

- **Session 1: How a coding agent works**
  - Describe a coding agent as a model in a loop with tools
  - Classify each step of a transcript as search, read, edit or test
  - Recognise over-engineering, stopping short and destructive actions in a run
  - [Lab 1.1: Annotate a recorded agent run (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D1_1_annotate_recorded_agent.html)
- **Session 2: Reading code by hand (assessed AI-off checkpoint)**
  - Trace a request through the modules it visits
  - Predict what a function returns before running it
  - Locate the cause of a failing test and fix it by hand
  - [Lab 1.2: Trace a booking request to a failing test (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D1_2_trace_booking_request.html)
- **Session 3: From request to specification**
  - Rewrite a request as acceptance criteria in given, when, then form
  - Separate what is in scope, out of scope and still open
  - Decide when a task should not go to an agent
  - [Lab 1.3: A specification with five acceptance criteria (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D1_3_turn_product_owner.html)
- **Session 4: Plans an agent can follow**
  - Break a specification into steps of a few files each
  - Give every step a check that is one command
  - Estimate which steps need a person and which an agent can take
  - [Lab 1.4: A plan with a check for every step (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D1_4_break_supplied_specification.html)

### Day 2: Make the repository agent-ready

Slides: https://sdaiaacademy.github.io/ae-204/slides/day2.md

- **Session 1: Context files that stay short**
  - Write a context file with build, test and style commands
  - Decide what belongs in the file and what does not
  - Measure what the file saves in an agent's steps
  - [Lab 2.1: A context file under 100 lines (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D2_1_write_context_file.html)
- **Session 2: Skills and hooks**
  - Package a recurring task as a skill an agent loads on demand
  - Add a hook that runs a check after every edit
  - Choose between a context file, a skill, a hook and a tool server
  - [Lab 2.2: A skill and a linter hook (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D2_2_package_recurring_task.html)
- **Session 3: Permissions, sandboxes and secrets**
  - Run an agent in a worktree apart from your own checkout
  - Scope what an agent may read, run and reach on the network
  - Confirm each limit from the transcript
  - [Lab 2.3: A worktree, an allow-list and a secret out of reach (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D2_3_run_agent_separate.html)
- **Session 4: Executing in small steps**
  - Delegate one plan step at a time with its check
  - Review each diff against the step before the next begins
  - Reject a change the plan did not ask for
  - [Lab 2.4: Two plan steps, reviewed one at a time (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D2_4_have_agent_implement.html)

### Day 3: Verify and review

Slides: https://sdaiaacademy.github.io/ae-204/slides/day3.md

- **Session 1: Tests as the contract**
  - Write acceptance tests from a specification before any code
  - Protect the tests so an agent cannot change them
  - Use type checks and linters as part of the contract
  - [Lab 3.1: Acceptance tests first, then the agent (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D3_1_write_acceptance_tests.html)
- **Session 2: Property-based and mutation testing**
  - Write property-based tests for a pricing rule
  - Run mutation testing and read the survivors
  - Report what the original tests missed
  - [Lab 3.2: Properties and mutants on the pricing rule (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D3_2_add_property_tests.html)
- **Session 3: Reviewing by risk**
  - Assign a risk tier to a change by what it touches
  - Apply a review checklist to an agent's pull request
  - Decide merge, revise or reject and give the reasons
  - [Lab 3.3: Three agent pull requests, three decisions (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D3_3_review_three_agent.html)
- **Session 4: Security of generated code**
  - Scan a change for insecure code and written secrets
  - Audit dependencies for known vulnerabilities
  - Fix the findings and say what a fix does not undo
  - [Lab 3.4: Scan, audit and fix a vulnerable change (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D3_4_scan_changes_dependencies.html)

### Day 4: Integrate and deliver

Slides: https://sdaiaacademy.github.io/ae-204/slides/day4.md

- **Session 1: Continuous integration as the gate**
  - Write a pipeline with tests, type checks, a scan and an audit
  - Order the stages so the first failure arrives fast
  - Show the pipeline failing on a vulnerable change and passing after the fix
  - [Lab 4.1: A pipeline that stops a vulnerable change (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D4_1_build_pipeline_tests.html)
- **Session 2: Debugging a regression**
  - Write a test that reproduces a reported regression
  - Find the first bad commit with bisection
  - Compare a diagnosis by evidence with an agent's diagnosis
  - [Lab 4.2: Bisect a regression, then ask the agent (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D4_2_locate_regression_tests.html)
- **Session 3: Explaining a change**
  - Write a pull request description a maintainer can review in five minutes
  - State how a change was verified and what was not tested
  - Write a change note for the people who use the service
  - [Lab 4.3: A pull request description and a change note (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D4_3_write_pull_request.html)
- **Session 4: Team rules for agent use**
  - Draft team rules that set autonomy levels and review tiers
  - State which data and decisions never go to an agent or a hosted model
  - Choose a capstone feature and draft its first criteria
  - [Lab 4.4: The team's agent-use rules (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D4_4_draft_team_s.html)

### Capstone: Capstone project presentations

Slides: https://sdaiaacademy.github.io/ae-204/slides/capstone.md

## Capstone

A feature delivered through the full cycle to one of three supplied repositories or an approved open-source project, submitted as a public repository or pull request with specification, plan, agent transcripts, tests and pipeline results, and a README reporting mutation score and review findings, followed by an eight-minute defence and four minutes of questions

**What you submit:** A public repository, or a pull request to an approved open-source project, that holds the specification, the plan, the agent transcripts, the tests and the pipeline results, with a README that reports the mutation score before and after and the review findings. Then an eight-minute live defence and four minutes of questions, in which the participant explains a diff the assessor selects and predicts what a failing test will report.

**Rubric:**

- Specification and plan: 20%
- Agent configuration and permissions: 15%
- Tests and mutation score: 25%
- Review and security findings: 20%
- Pipeline and change note: 20%

## Outcomes

- **LO1** Analyse an unfamiliar code base by hand to trace a request path and locate the cause of a failing test, given the booking-service repository, one failing test and no AI assistance (Applied) Evidence: a written trace and a fix that makes the test pass in a supervised session
- **LO2** Draft a specification with acceptance criteria and a plan of small, verifiable steps before delegating work to an agent, given a feature request written by a non-technical product owner (Applied) Evidence: a specification file and a plan that the assessor checks against the merged change
- **LO3** Configure a repository for agent work with a short context file, one reusable skill, scoped permissions and commands for tests and linting, given the booking repository and an open-source or commercial coding agent (Applied) Evidence: a configuration commit and an agent transcript showing the agent running the tests before it proposes a change
- **LO4** Test agent-written code with unit, property-based and mutation tests and report what the original tests missed, given an agent-produced pull request that changes a pricing rule (Applied) Evidence: a test report with the mutation score before and after and each surviving mutant explained
- **LO5** Apply a risk-based review checklist to agent pull requests, including security scanning of the change and its dependencies, given three pull requests with seeded defects, one vulnerable dependency and one hard-coded secret (Applied) Evidence: review comments that find at least four of the five seeded problems, with a merge, revise or reject decision for each
- **LO6** Configure continuous integration that runs tests, type checks, security scans and a dependency audit on every change, given a repository with no pipeline (Applied) Evidence: a pipeline run that fails on a seeded vulnerable change and passes after the fix
- **LO7** Deliver a feature through the specify, plan, execute and verify cycle with an agent and defend each design decision to a reviewer, given a new feature request, the configured repository and a fixed time box (Performance) Evidence: a merged pull request with specification, agent transcript, tests and a change note, defended live

## Tools

- **Coding agent:** goose, OpenCode, Claude Code, Codex, GitHub Copilot
- **Agent configuration conventions:** AGENTS.md, Agent Skills
- **Language model for the agent:** a free hosted open-weight model, a locally served open-weight model, any commercial API
- **Unit and property-based testing:** pytest, Hypothesis
- **Mutation testing:** mutmut, Cosmic Ray
- **Linting and type checking:** Ruff, mypy, Pyright
- **Security and dependency scanning:** Semgrep, Bandit, pip-audit
- **Continuous integration:** GitHub Actions, GitLab CI
- **Isolation for agent work:** Git worktrees, containers

## Prerequisites

- FN-101 Python for Data and AI Work
- FN-102 Command Line, Git and Reproducible Projects
- Uses Git branches and pull requests
- Reads and writes Python tests

## Sources

### National references

- [Data Classification Policy (National Data Management Office, SDAIA)](https://sdaia.gov.sa/en/SDAIA/about/Documents/DataClassificationPolicy.pdf)
- [Personal Data Protection Law](https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf)
- [Implementing Regulation of the Personal Data Protection Law](https://sdaia.gov.sa/en/SDAIA/about/Documents/ImplementingRegulationPersonalDataProtectionLaw.pdf)
- [Generative AI Guideline for Government (SDAIA)](https://sdaia.gov.sa/en/SDAIA/about/Files/GenAIGuidelinesForGovernmentENCompressed.pdf)
- [Principles of AI Ethics (SDAIA)](https://sdaia.gov.sa/en/SDAIA/about/Documents/ai-principles.pdf)

### Coding agents and their conventions

- [AGENTS.md, the context-file convention](https://agents.md/)
- [Agent Skills, the skill-folder convention](https://agentskills.io/)
- [Model Context Protocol (tool servers)](https://modelcontextprotocol.io/)
- [goose, an open-source coding agent](https://github.com/block/goose)
- [OpenCode, an open-source coding agent](https://github.com/sst/opencode)
- [Claude Code documentation](https://code.claude.com/docs/en/overview)
- [Codex, a coding agent](https://github.com/openai/codex)
- [GitHub Copilot](https://github.com/features/copilot)
- [OWASP Top 10 for Large Language Model Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/)

### Testing and verification

- [pytest documentation](https://docs.pytest.org/en/stable/)
- [Hypothesis, property-based testing for Python](https://github.com/HypothesisWorks/hypothesis)
- [mutmut, a mutation tester](https://mutmut.readthedocs.io/en/latest/)
- [Cosmic Ray, a mutation tester](https://cosmic-ray.readthedocs.io/en/latest/)
- [Ruff, a linter and formatter](https://docs.astral.sh/ruff/)
- [mypy, a type checker](https://mypy.readthedocs.io/en/stable/)
- [Pyright, a type checker](https://microsoft.github.io/pyright/)
- [uv, the Python project manager the labs use](https://docs.astral.sh/uv/)

### Security scanning and integration

- [Bandit, a security linter for Python](https://bandit.readthedocs.io/en/latest/)
- [pip-audit, an auditor of Python dependencies](https://github.com/pypa/pip-audit)
- [pip-licenses, a lister of the licences of installed Python packages](https://github.com/raimon49/pip-licenses)
- [Semgrep, a static analysis tool](https://github.com/semgrep/semgrep)
- [GitHub Actions documentation](https://docs.github.com/en/actions)
- [GitLab CI/CD documentation](https://docs.gitlab.com/ci/)
- [git worktree](https://git-scm.com/docs/git-worktree)
- [git bisect](https://git-scm.com/docs/git-bisect)

---

SDAIA Academy · AI Engineering Track · Software Engineering with Coding Agents

Course version 2027.1.0 · engine 1.0.0 · built 2026-12-09 · commit 345370f
