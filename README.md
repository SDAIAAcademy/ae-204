<!-- academy:title -->
# Software Engineering with Coding Agents

هندسة البرمجيات باستخدام وكلاء البرمجة

AI Engineering Track · SDAIA Academy · AE-204 · Level 200

Direct a coding agent through specify, plan, execute and verify, and stay accountable for every merged line

Participants build and change software by directing coding agents while staying accountable for every merged line. On the booking-service repository of a fictional government digital-services unit, they read and debug code by hand, write a specification and a plan before delegating, make the repository agent-ready with a short context file, a skill and test commands, run an agent with scoped permissions in an isolated worktree, review its changes by risk, add property-based and mutation tests, scan generated code and dependencies for vulnerabilities, and gate everything in continuous integration. One assessed checkpoint is done without AI.

**Format:** Intensive: 4 teaching days of four sessions and a capstone day, with guided pre-work and a tracked follow-up task

**Course page:** https://sdaiaacademy.github.io/ae-204/
<!-- /academy:title -->

## Outcomes

| | Outcomes | Level | Evidence |
|---|---|---|---|
| LO1 | Analyse an unfamiliar code base by hand to trace a request path and locate the cause of a failing test, given the booking-service repository, one failing test and no AI assistance | Applied | a written trace and a fix that makes the test pass in a supervised session |
| LO2 | Draft a specification with acceptance criteria and a plan of small, verifiable steps before delegating work to an agent, given a feature request written by a non-technical product owner | Applied | a specification file and a plan that the assessor checks against the merged change |
| LO3 | Configure a repository for agent work with a short context file, one reusable skill, scoped permissions and commands for tests and linting, given the booking repository and an open-source or commercial coding agent | Applied | a configuration commit and an agent transcript showing the agent running the tests before it proposes a change |
| LO4 | Test agent-written code with unit, property-based and mutation tests and report what the original tests missed, given an agent-produced pull request that changes a pricing rule | Applied | a test report with the mutation score before and after and each surviving mutant explained |
| LO5 | Apply a risk-based review checklist to agent pull requests, including security scanning of the change and its dependencies, given three pull requests with seeded defects, one vulnerable dependency and one hard-coded secret | Applied | review comments that find at least four of the five seeded problems, with a merge, revise or reject decision for each |
| LO6 | Configure continuous integration that runs tests, type checks, security scans and a dependency audit on every change, given a repository with no pipeline | Applied | a pipeline run that fails on a seeded vulnerable change and passes after the fix |
| LO7 | Deliver a feature through the specify, plan, execute and verify cycle with an agent and defend each design decision to a reviewer, given a new feature request, the configured repository and a fixed time box | Performance | a merged pull request with specification, agent transcript, tests and a change note, defended live |

<!-- academy:units -->
## Units

| Unit | Title | Sessions | Slides |
|---|---|---|---|
| Day 1 | Read, specify, plan | How a coding agent works; Reading code by hand (assessed AI-off checkpoint); From request to specification; Plans an agent can follow | [`slides/day1.html`](slides/day1.html) |
| Day 2 | Make the repository agent-ready | Context files that stay short; Skills and hooks; Permissions, sandboxes and secrets; Executing in small steps | [`slides/day2.html`](slides/day2.html) |
| Day 3 | Verify and review | Tests as the contract; Property-based and mutation testing; Reviewing by risk; Security of generated code | [`slides/day3.html`](slides/day3.html) |
| Day 4 | Integrate and deliver | Continuous integration as the gate; Debugging a regression; Explaining a change; Team rules for agent use | [`slides/day4.html`](slides/day4.html) |
| Capstone | Capstone project presentations |  | [`slides/capstone.html`](slides/capstone.html) |
<!-- /academy:units -->

## Case study

**Sahat Digital Services Unit** is a fictional government unit. It runs **Hajz** (حجز), the venue-booking service for a city's public halls, sports courts and meeting rooms: a Python code base of about 2,000 lines with its tests, with pricing, refund and booking rules, seeded defects, a pinned dependency with known vulnerabilities, no pipeline and a README that is out of date. Every lab changes Hajz from its own tagged branch. Most labs use **Sanad** (سند), a small open coding agent shipped with the course in one file.

The roles: the product owner, the maintainer and tech lead, the security engineer and the platform engineer. Everything is synthetic: the venues, the customers, the phone numbers and the keys that the labs find in the code. The lab kit builds the repository with fixed authors and dates, so every participant has the same commit ids.

How the labs work, the workspace, the agent and its recorded models are described in [`labs/README.md`](labs/README.md).

<!-- academy:labs -->
## Labs

Every lab is a page in `labs/`, opened from the course page and from the lab slide of its session.

| | Session | Lab | File |
|---|---|---|---|
| 1.1 | Day 1 · Session 1 | Annotate a recorded agent run | [`D1_1_annotate_recorded_agent.html`](labs/D1_1_annotate_recorded_agent.html) |
| 1.2 | Day 1 · Session 2 | Trace a booking request to a failing test | [`D1_2_trace_booking_request.html`](labs/D1_2_trace_booking_request.html) |
| 1.3 | Day 1 · Session 3 | A specification with five acceptance criteria | [`D1_3_turn_product_owner.html`](labs/D1_3_turn_product_owner.html) |
| 1.4 | Day 1 · Session 4 | A plan with a check for every step | [`D1_4_break_supplied_specification.html`](labs/D1_4_break_supplied_specification.html) |
| 2.1 | Day 2 · Session 1 | A context file under 100 lines | [`D2_1_write_context_file.html`](labs/D2_1_write_context_file.html) |
| 2.2 | Day 2 · Session 2 | A skill and a linter hook | [`D2_2_package_recurring_task.html`](labs/D2_2_package_recurring_task.html) |
| 2.3 | Day 2 · Session 3 | A worktree, an allow-list and a secret out of reach | [`D2_3_run_agent_separate.html`](labs/D2_3_run_agent_separate.html) |
| 2.4 | Day 2 · Session 4 | Two plan steps, reviewed one at a time | [`D2_4_have_agent_implement.html`](labs/D2_4_have_agent_implement.html) |
| 3.1 | Day 3 · Session 1 | Acceptance tests first, then the agent | [`D3_1_write_acceptance_tests.html`](labs/D3_1_write_acceptance_tests.html) |
| 3.2 | Day 3 · Session 2 | Properties and mutants on the pricing rule | [`D3_2_add_property_tests.html`](labs/D3_2_add_property_tests.html) |
| 3.3 | Day 3 · Session 3 | Three agent pull requests, three decisions | [`D3_3_review_three_agent.html`](labs/D3_3_review_three_agent.html) |
| 3.4 | Day 3 · Session 4 | Scan, audit and fix a vulnerable change | [`D3_4_scan_changes_dependencies.html`](labs/D3_4_scan_changes_dependencies.html) |
| 4.1 | Day 4 · Session 1 | A pipeline that stops a vulnerable change | [`D4_1_build_pipeline_tests.html`](labs/D4_1_build_pipeline_tests.html) |
| 4.2 | Day 4 · Session 2 | Bisect a regression, then ask the agent | [`D4_2_locate_regression_tests.html`](labs/D4_2_locate_regression_tests.html) |
| 4.3 | Day 4 · Session 3 | A pull request description and a change note | [`D4_3_write_pull_request.html`](labs/D4_3_write_pull_request.html) |
| 4.4 | Day 4 · Session 4 | The team's agent-use rules | [`D4_4_draft_team_s.html`](labs/D4_4_draft_team_s.html) |
<!-- /academy:labs -->

## Capstone

A feature delivered through the full cycle to one of three supplied repositories or an approved open-source project, submitted as a public repository or pull request with specification, plan, agent transcripts, tests and pipeline results, and a README reporting mutation score and review findings, followed by an eight-minute defence and four minutes of questions

**Submission:** A public repository, or a pull request to an approved open-source project, that holds the specification, the plan, the agent transcripts, the tests and the pipeline results, with a README that reports the mutation score before and after and the review findings. Then an eight-minute live defence and four minutes of questions, in which the participant explains a diff the assessor selects and predicts what a failing test will report.

The three supplied repositories are Hajz and two smaller services of the same unit, in [`labs/capstone/`](labs/capstone/), each with three feature requests to choose from.

## Prerequisites

- FN-101 Python for Data and AI Work
- FN-102 Command Line, Git and Reproducible Projects
- Uses Git branches and pull requests
- Reads and writes Python tests

<!-- academy:tools -->
## Tools

Each line is a capability; the examples are interchangeable.

- **Coding agent:** goose, OpenCode, Claude Code, Codex, GitHub Copilot
- **Agent configuration conventions:** AGENTS.md, Agent Skills
- **Language model for the agent:** a free hosted open-weight model, a locally served open-weight model, any commercial API
- **Unit and property-based testing:** pytest, Hypothesis
- **Mutation testing:** mutmut, Cosmic Ray
- **Linting and type checking:** Ruff, mypy, Pyright
- **Security and dependency scanning:** Semgrep, Bandit, pip-audit
- **Continuous integration:** GitHub Actions, GitLab CI
- **Isolation for agent work:** Git worktrees, containers
<!-- /academy:tools -->

<!-- academy:sources -->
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
<!-- /academy:sources -->

### National references

- NDMO Data Classification Policy: <https://sdaia.gov.sa/en/SDAIA/about/Documents/DataClassificationPolicy.pdf>
- Personal Data Protection Law and its implementing regulations: <https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf> and <https://sdaia.gov.sa/en/SDAIA/about/Documents/ImplementingRegulationPersonalDataProtectionLaw.pdf>
- SDAIA Generative AI Guidelines (the guideline for government): <https://sdaia.gov.sa/en/SDAIA/about/Files/GenAIGuidelinesForGovernmentENCompressed.pdf>
- SDAIA AI Ethics Principles: <https://sdaia.gov.sa/en/SDAIA/about/Documents/ai-principles.pdf>
