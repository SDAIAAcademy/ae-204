<!-- academy:title -->
# Software Engineering and Integration for AI Services

هندسة البرمجيات والتكامل لخدمات الذكاء الاصطناعي

AI Engineering Track · SDAIA Academy · AE-204 · Level 200

Read, test, review and secure code that agents write, then integrate a model-backed service that keeps its contract through slow, failing and rate-limited dependencies

Participants work as engineers on a model-backed public service, with coding agents as their everyday tool and every merged line their own. On the booking service of a fictional government digital-services unit and its new request assistant, they read and debug code by hand, write acceptance tests first, review and secure generated changes, and then integrate the assistant with a stand-in hosted model whose faults are injected on purpose: HTTP status semantics, schema validation of model output before any write, deadlines and cancellation, retries with backoff, jitter and a budget, durable queues during an outage, batch endpoints under rate limits, keep-alive connections, caching by input, streaming through a gateway, configuration and secrets at run time, contract checks against the hosted model, a pipeline that gates every change, migration behind a facade, and the choice between rolling back and fixing forward. One assessed checkpoint is done without AI.

**Format:** Intensive: 4 teaching days of four sessions and a capstone day, with guided pre-work and a tracked follow-up task

**Course page:** https://sdaiaacademy.github.io/ae-204/
<!-- /academy:title -->

## Outcomes

| | Outcomes | Level | Evidence |
|---|---|---|---|
| LO1 | Analyse an unfamiliar code base by hand to trace a request path and locate the cause of a failing test or a regression, given the booking-service repository, one failing test and no AI assistance | Applied | a written trace and a fix that makes the test pass in a supervised session |
| LO2 | Verify changes written by a coding agent with acceptance tests written first, a risk-based review and security scans of the code, its dependencies and its secrets, given agent pull requests with seeded defects, one vulnerable dependency and one hard-coded secret | Applied | protected acceptance tests, review decisions that find at least four of the five seeded problems, and a findings note with the fixes |
| LO3 | Implement the HTTP contract of a model-backed endpoint: status codes that separate client errors from server faults, schema validation of model output before any write with a repair and review path, and request and model version identifiers in every answer, given a booking-request service and a stand-in model | Applied | the endpoint passing its contract cases and a measured run in which no invalid row is written |
| LO4 | Implement deadlines, timeouts, cancellation and retries with exponential backoff, jitter and a retry budget across a call chain, and calculate the load that retries add, given a local service whose model dependency fails and slows down on purpose | Applied | measured runs before and after: abandoned requests, orphan writes and calls to the failing dependency |
| LO5 | Choose and measure the mechanisms that keep a service working under outages and load: durable queues and asynchronous jobs, batch endpoints under rate limits, keep-alive connections, response caching keyed by input, streaming through a gateway, and configuration and secrets read at run time, given injected outages, rate limits, slow responses and a key rotation | Applied | measured runs before and after for each mechanism, with the reason for each choice |
| LO6 | Change a live model-backed service safely: a pipeline that installs from the lock file and gates every change, contract checks against the hosted model, migration behind a facade with retained input-output comparison, and rollback or fix-forward chosen from the evidence, given a service with stubs only, a legacy path and a reported regression | Applied | a pipeline run that fails on a seeded vulnerable change and passes after the fix, a failing then passing contract check, and a migration decision backed by measured agreement |
| LO7 | Harden one model-backed integration end to end and defend each design decision to a reviewer, given a supplied service, a stand-in model with injected faults and a fixed time box | Performance | a repository or pull request with contract and fault tests, a pipeline run and measured results before and after, defended live |

<!-- academy:units -->
## Units

| Unit | Title | Sessions | Slides |
|---|---|---|---|
| Day 1 | Read, test, review and secure | Reading code by hand (assessed AI-off checkpoint); Tests as the contract; Reviewing generated code by risk; Securing generated code | [`slides/day1.html`](slides/day1.html) |
| Day 2 | Contracts, deadlines and retries | HTTP contracts and status semantics; Validating model output before it is written; Deadlines, timeouts and cancellation; Retries, backoff and retry budgets | [`slides/day2.html`](slides/day2.html) |
| Day 3 | Outages, load and configuration | Queues and asynchronous jobs; Batch endpoints, rate limits and connection pools; Caching by input, and streaming through a gateway; Configuration and secrets at run time | [`slides/day3.html`](slides/day3.html) |
| Day 4 | Change a live service safely | Stubs and contract checks against the hosted model; Continuous integration as the gate; Migrating behind a facade; A regression in production: roll back, then debug | [`slides/day4.html`](slides/day4.html) |
| Capstone | Capstone project presentations |  | [`slides/capstone.html`](slides/capstone.html) |
<!-- /academy:units -->

## Case study

A fictional digital-services unit of a city government (the case organisation) runs **the booking service** (خدمة الحجز) for the city's public halls, sports courts and meeting rooms: a Python code base of about 2,000 lines with its tests, with pricing, refund and booking rules, seeded defects, a pinned dependency with known vulnerabilities, no pipeline and a README that is out of date. Its new **booking assistant** (مساعد طلبات الحجز) reads a booking request in Arabic or English with a hosted model and writes a draft for staff. In the labs the model is a **stand-in** that runs on the participant's laptop: it needs no key, gives the same answer every time, and fails, slows down, limits and changes version on purpose. Every lab starts from its own tagged branch. Some labs use **Sanad** (سند), a small open coding agent shipped with the course in one file, with a recorded model.

The roles: the product owner, the maintainer and tech lead, the security engineer and the platform engineer. Everything is synthetic: the venues, the customers, the booking requests, the phone numbers and the keys that the labs find in the code. The lab kit builds the repository with fixed authors and dates, so every participant has the same commit ids and the same measured numbers.

How the labs work, the workspace, the stand-in model and the measuring tool are described in [`labs/README.md`](labs/README.md).

## How the course runs

- **Before Day 1:** the pre-work in [`labs/prework/`](labs/prework/README.md), about two hours of code-reading drills, and the setup of the workspace.
- **Opening of Day 1:** the week, the case and a check of the workspace, then an entry quiz before session 1: five questions, ten minutes, on paper. It is a self-check and carries no marks; it shows the trainer what to recall before session 1. The ten minutes come from the setup, which is done before Day 1.
- **Teaching days:** four days of four sessions; every session ends in a 25-minute lab on the case.
- **Capstone day:** the defences.

## Capstone

One model-backed integration hardened end to end, on the booking assistant with one of three supplied requests or on an approved open-source service, submitted as a public repository or pull request with contract and fault tests, a pipeline and a README that reports results measured before and after under injected faults, followed by an eight-minute defence and four minutes of questions

**Submission:** A public repository, or a pull request to an approved open-source project, that holds the change, its contract and fault tests, a contract check against the hosted (or stand-in) model, the pipeline results, and a README that reports the measured results before and after under the injected faults, with each design decision and its reason. Then an eight-minute live defence and four minutes of questions, in which the participant explains a diff the assessor selects and predicts what a fault scenario will report.

The three requests for the booking assistant are in [`labs/capstone/booking-assistant-REQUESTS.md`](labs/capstone/booking-assistant-REQUESTS.md); the brief and the README template are in [`labs/capstone/`](labs/capstone/).

## Prerequisites

- FN-101 Python for Data and AI Work
- FN-102 Command Line, Git and Reproducible Projects
- AE-203 Building Applications on Language Models
- Uses Git branches and pull requests
- Reads and writes Python tests

## Tools

Each line is a capability; the examples are interchangeable.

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
<!-- /academy:sources -->

### National references

- NDMO Data Classification Policy: <https://sdaia.gov.sa/en/SDAIA/about/Documents/DataClassificationPolicy.pdf>
- Personal Data Protection Law and its implementing regulations: <https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf> and <https://sdaia.gov.sa/en/SDAIA/about/Documents/ImplementingRegulationPersonalDataProtectionLaw.pdf>
- SDAIA Generative AI Guidelines (the guideline for government): <https://sdaia.gov.sa/en/SDAIA/about/Files/GenAIGuidelinesForGovernmentENCompressed.pdf>
- SDAIA AI Ethics Principles: <https://sdaia.gov.sa/en/SDAIA/about/Documents/ai-principles.pdf>
