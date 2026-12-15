---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.2.0"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/index.html"
---

# Software Engineering and Integration for AI Services

هندسة البرمجيات والتكامل لخدمات الذكاء الاصطناعي

AI Engineering Track · 4 teaching days + capstone day · 26 hours · Level 200

Read, test, review and secure code that agents write, then integrate a model-backed service that keeps its contract through slow, failing and rate-limited dependencies

Participants work as engineers on a model-backed public service, with coding agents as their everyday tool and every merged line their own. On the booking service of a fictional government digital-services unit and its new request assistant, they read and debug code by hand, write acceptance tests first, review and secure generated changes, and then integrate the assistant with a stand-in hosted model whose faults are injected on purpose: HTTP status semantics, schema validation of model output before any write, deadlines and cancellation, retries with backoff, jitter and a budget, durable queues during an outage, batch endpoints under rate limits, keep-alive connections, caching by input, streaming through a gateway, configuration and secrets at run time, contract checks against the hosted model, a pipeline that gates every change, migration behind a facade, and the choice between rolling back and fixing forward. One assessed checkpoint is done without AI.

**Who it is for:** Practitioners. Graduates and early-career developers who have completed the FN courses or passed the placement test, and software engineers moving into AI work.

**Format:** Intensive: 4 teaching days of four sessions and a capstone day, with guided pre-work and a tracked follow-up task

## The case study

**The booking service of a city's digital-services unit.** A fictional digital-services unit of a city government (the case organisation) runs the booking service for the city's public halls, sports courts and meeting rooms: a Python code base with pricing, refund and booking rules, seeded defects, a vulnerable dependency and a stale README. This year the digital-services unit adds the booking assistant, which turns a booking request written in Arabic or English into a draft booking with a hosted language model. In the labs that model is a local stand-in with faults injected on purpose (slow, failing, rate-limited, changed by its provider), so every number is measured on a laptop with no key. Coding agents are the everyday tool, with Sanad, a small open coding agent shipped with the course; all data is synthetic and every commit id is the same on every machine.

## The course

### Day 1: Read, test, review and secure

Slides: https://sdaiaacademy.github.io/ae-204/slides/day1.md

- **Session 1: Reading code by hand (assessed AI-off checkpoint)**
  - Trace a request through the modules it visits
  - Predict what a function returns before running it
  - Locate the cause of a failing test and fix it by hand
  - [Lab 1.1: Trace a booking request to a failing test (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D1_1_trace_booking_request.html)
- **Session 2: Tests as the contract**
  - Write acceptance tests from a specification before any code
  - Protect the tests so an agent cannot change them
  - State a property that must hold for every input
  - [Lab 1.2: Acceptance tests first, then the agent (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D1_2_write_acceptance_tests.html)
- **Session 3: Reviewing generated code by risk**
  - Assign a risk tier to a change by what it touches
  - Apply a review checklist to an agent's pull request
  - Decide merge, revise or reject and give the reasons
  - [Lab 1.3: Three agent pull requests, three decisions (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D1_3_review_three_agent.html)
- **Session 4: Securing generated code**
  - Scan a change for insecure code and written secrets
  - Audit dependencies for known vulnerabilities
  - Fix the findings and say what a fix does not undo
  - [Lab 1.4: Scan, audit and fix a vulnerable change (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D1_4_scan_changes_dependencies.html)

### Day 2: Contracts, deadlines and retries

Slides: https://sdaiaacademy.github.io/ae-204/slides/day2.md

- **Session 1: HTTP contracts and status semantics**
  - Map each failure to a status that tells the caller to fix the request or try again later
  - Return error bodies with a request id and no stack trace or secret
  - Return the request id and the model and prompt versions with every answer
  - [Lab 2.1: A contract the callers can rely on (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D2_1_contract_callers_rely.html)
- **Session 2: Validating model output before it is written**
  - Validate model output against a schema before any write
  - Repair once with the validation errors, then route what still fails to people
  - Record the request, model and prompt versions with every stored row
  - [Lab 2.2: Nothing invalid reaches the table (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D2_2_nothing_invalid_reaches.html)
- **Session 3: Deadlines, timeouts and cancellation**
  - Set each call's timeout from the time left before the caller's deadline
  - Pass the deadline to the next service in a header
  - Stop work and writes that the caller can no longer use
  - [Lab 2.3: One deadline down the chain (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D2_3_one_deadline_down.html)
- **Session 4: Retries, backoff and retry budgets**
  - Retry only failures that may pass on a later attempt
  - Spread retries with exponential backoff and jitter
  - Cap retries with a budget and calculate the load they add
  - [Lab 2.4: Stop the retry storm (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D2_4_stop_retry_storm.html)

### Day 3: Outages, load and configuration

Slides: https://sdaiaacademy.github.io/ae-204/slides/day3.md

- **Session 1: Queues and asynchronous jobs**
  - Accept work into a durable queue and answer 202 with a job id
  - Make the worker safe to run twice for the same job
  - Move jobs that keep failing to a dead-letter state that people can see
  - [Lab 3.1: Keep every request through an outage (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D3_1_keep_every_request.html)
- **Session 2: Batch endpoints, rate limits and connection pools**
  - Choose between single calls and a batch endpoint from the limits and the deadline
  - Pace calls to stay under a provider's rate limit
  - Reuse connections and count what each new connection costs
  - [Lab 3.2: The nightly re-check of 100 requests (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D3_2_nightly_recheck_requests.html)
- **Session 3: Caching by input, and streaming through a gateway**
  - Key a response cache on the normalised input and the model and prompt versions
  - Decide what may be cached and for how long
  - Find and switch off the buffering that delays a stream
  - [Lab 3.3: Cache the repeats, unblock the stream (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D3_3_cache_repeats_unblock.html)
- **Session 4: Configuration and secrets at run time**
  - Decide which settings are read at start and which while running
  - Read secrets from a store so that a rotation needs no restart
  - Keep secrets out of logs, error bodies and the repository
  - [Lab 3.4: Rotate the key without a restart (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D3_4_rotate_key_without.html)

### Day 4: Change a live service safely

Slides: https://sdaiaacademy.github.io/ae-204/slides/day4.md

- **Session 1: Stubs and contract checks against the hosted model**
  - Test the service against stubs on every change
  - Check the hosted model against the contract before a version change
  - Pin the model version and refresh the stubs from real answers
  - [Lab 4.1: Green on stubs, red on the hosted model (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D4_1_green_stubs_red.html)
- **Session 2: Continuous integration as the gate**
  - Write a pipeline that installs from the lock file and runs tests, type checks, a scan and an audit
  - Order the stages so the first failure arrives fast
  - Show the pipeline failing on a vulnerable change and passing after the fix
  - [Lab 4.2: A pipeline that stops a vulnerable change (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D4_2_build_pipeline_tests.html)
- **Session 3: Migrating behind a facade**
  - Put a facade in front of the old path so that callers see no change
  - Compare old and new outputs on retained real inputs
  - Move traffic slice by slice on measured agreement
  - [Lab 4.3: Shadow the new extractor behind the facade (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D4_3_shadow_new_extractor.html)
- **Session 4: A regression in production: roll back, then debug**
  - Choose between rollback and fix-forward from what is known about the cause
  - Write a test that reproduces a reported regression
  - Find the first bad commit with bisection
  - [Lab 4.4: Roll back, then bisect the regression (25 min)](https://sdaiaacademy.github.io/ae-204/labs/D4_4_locate_regression_tests.html)

### Capstone: Capstone project presentations

Slides: https://sdaiaacademy.github.io/ae-204/slides/capstone.md

## Capstone

One model-backed integration hardened end to end, on the booking assistant with one of three supplied requests or on an approved open-source service, submitted as a public repository or pull request with contract and fault tests, a pipeline and a README that reports results measured before and after under injected faults, followed by an eight-minute defence and four minutes of questions

**What you submit:** A public repository, or a pull request to an approved open-source project, that holds the change, its contract and fault tests, a contract check against the hosted (or stand-in) model, the pipeline results, and a README that reports the measured results before and after under the injected faults, with each design decision and its reason. Then an eight-minute live defence and four minutes of questions, in which the participant explains a diff the assessor selects and predicts what a fault scenario will report.

**Rubric:**

- Contract, status codes and validation before writes: 20%
- Deadlines, retries, queues and limits: 25%
- Caching, configuration and secrets: 15%
- Tests, contract checks and pipeline: 25%
- Measured evidence and the defence: 15%

## Outcomes

- **LO1** Analyse an unfamiliar code base by hand to trace a request path and locate the cause of a failing test or a regression, given the booking-service repository, one failing test and no AI assistance (Applied) Evidence: a written trace and a fix that makes the test pass in a supervised session
- **LO2** Verify changes written by a coding agent with acceptance tests written first, a risk-based review and security scans of the code, its dependencies and its secrets, given agent pull requests with seeded defects, one vulnerable dependency and one hard-coded secret (Applied) Evidence: protected acceptance tests, review decisions that find at least four of the five seeded problems, and a findings note with the fixes
- **LO3** Implement the HTTP contract of a model-backed endpoint: status codes that separate client errors from server faults, schema validation of model output before any write with a repair and review path, and request and model version identifiers in every answer, given a booking-request service and a stand-in model (Applied) Evidence: the endpoint passing its contract cases and a measured run in which no invalid row is written
- **LO4** Implement deadlines, timeouts, cancellation and retries with exponential backoff, jitter and a retry budget across a call chain, and calculate the load that retries add, given a local service whose model dependency fails and slows down on purpose (Applied) Evidence: measured runs before and after: abandoned requests, orphan writes and calls to the failing dependency
- **LO5** Choose and measure the mechanisms that keep a service working under outages and load: durable queues and asynchronous jobs, batch endpoints under rate limits, keep-alive connections, response caching keyed by input, streaming through a gateway, and configuration and secrets read at run time, given injected outages, rate limits, slow responses and a key rotation (Applied) Evidence: measured runs before and after for each mechanism, with the reason for each choice
- **LO6** Change a live model-backed service safely: a pipeline that installs from the lock file and gates every change, contract checks against the hosted model, migration behind a facade with retained input-output comparison, and rollback or fix-forward chosen from the evidence, given a service with stubs only, a legacy path and a reported regression (Applied) Evidence: a pipeline run that fails on a seeded vulnerable change and passes after the fix, a failing then passing contract check, and a migration decision backed by measured agreement
- **LO7** Harden one model-backed integration end to end and defend each design decision to a reviewer, given a supplied service, a stand-in model with injected faults and a fixed time box (Performance) Evidence: a repository or pull request with contract and fault tests, a pipeline run and measured results before and after, defended live

## Tools

- **Coding agent:** goose, OpenCode, Claude Code, Codex, GitHub Copilot
- **Language model for the agent:** a free hosted open-weight model, a locally served open-weight model, any commercial API
- **Unit and property-based testing:** pytest, Hypothesis
- **Linting and type checking:** Ruff, mypy, Pyright
- **Security and dependency scanning:** Semgrep, Bandit, pip-audit
- **Schema validation:** JSON Schema, Pydantic
- **HTTP services and clients:** Python http.server and http.client, FastAPI, httpx
- **Durable queues:** a database table used as a queue, RabbitMQ, Redis Streams
- **Gateways and reverse proxies:** nginx, Envoy
- **Secret stores:** HashiCorp Vault, a cloud provider's secret manager, Kubernetes Secrets
- **Contract testing:** pytest with a contract marker, Pact, Schemathesis
- **Continuous integration:** GitHub Actions, GitLab CI

## Prerequisites

- FN-101 Python for Data and AI Work
- FN-102 Command Line, Git and Reproducible Projects
- AE-203 Building Applications on Language Models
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

- [goose, an open-source coding agent](https://github.com/block/goose)
- [OpenCode, an open-source coding agent](https://github.com/sst/opencode)
- [Claude Code documentation](https://code.claude.com/docs/en/overview)
- [Codex, a coding agent](https://github.com/openai/codex)
- [GitHub Copilot](https://github.com/features/copilot)
- [OWASP Top 10 for Large Language Model Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/)

### Testing and verification

- [pytest documentation](https://docs.pytest.org/en/stable/)
- [Hypothesis, property-based testing for Python](https://github.com/HypothesisWorks/hypothesis)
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
- [git bisect](https://git-scm.com/docs/git-bisect)

### Integration engineering

- [RFC 9110, HTTP Semantics (status codes, Retry-After)](https://www.rfc-editor.org/rfc/rfc9110)
- [RFC 6585, Additional HTTP Status Codes (429 Too Many Requests)](https://www.rfc-editor.org/rfc/rfc6585)
- [RFC 9111, HTTP Caching](https://www.rfc-editor.org/rfc/rfc9111)
- [JSON Schema](https://json-schema.org/)
- [gRPC: Deadlines](https://grpc.io/docs/guides/deadlines/)
- [Timeouts, retries and backoff with jitter (Amazon Builders' Library)](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)
- [OpenAI API: error codes (which errors to retry)](https://developers.openai.com/api/docs/guides/error-codes)
- [Claude API: errors and retries](https://platform.claude.com/docs/en/api/errors)
- [Vertex AI: retry strategy (Google Cloud)](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/retry-strategy)
- [Addressing Cascading Failures (Site Reliability Engineering, Google)](https://sre.google/sre-book/addressing-cascading-failures/)
- [Idempotency keys for HTTP (IETF draft, httpapi working group)](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/)
- [Server-sent events (HTML Living Standard)](https://html.spec.whatwg.org/multipage/server-sent-events.html)
- [nginx: proxy_buffering and X-Accel-Buffering](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_buffering)
- [The Twelve-Factor App: Config](https://12factor.net/config)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [Strangler Fig Application (Martin Fowler)](https://martinfowler.com/bliki/StranglerFigApplication.html)
- [Contract Test (Martin Fowler)](https://martinfowler.com/bliki/ContractTest.html)
- [uv: locking and syncing (uv sync --locked)](https://docs.astral.sh/uv/concepts/projects/sync/)

---

SDAIA Academy · AI Engineering Track · Software Engineering and Integration for AI Services

Course version 2027.2.0 · engine 1.0.4 · built 2026-12-15 · commit c00b520
