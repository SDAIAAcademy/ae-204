# Changes

## 2027.8.0 (2026-12-23)

The entry quiz has its place in Day 1. No lab, session, outcome, checkpoint key, quiz question or practice-question key changed.

- Entry quiz: ten minutes on paper at the end of the opening, before session 1. The setup slide (`workspace-setup`) announces it as a self-check without marks, and its notes say how to run it.
- The ten minutes come from the setup: the pre-work and the Quick start now ask participants to build the workspace before Day 1, and the opening only checks it. Sessions and labs keep their times.
- `labs/solutions/prework_answers.md` gains a table for the trainer: what to recall before session 1 for each missed question, and where session 1 uses it.
- Quick start and pre-work: where to get `git` and `uv`, and commands without trailing comments, which the macOS terminal passes on as arguments. The setup slide's notes say what to do in class when a workspace is missing.
- README: a short section on how the course runs. Day 1: a few words cut on `workspace-setup` and `read-a-diff` to make room.

## 2027.7.0 (2026-12-22)

The entry quiz exists, and Day 2 recalls the retry rule for one call in one line. No lab, lab result, session, outcome, checkpoint key or practice-question key changed.

- Entry quiz: `labs/solutions/prework_answers.md` held a recipe. It now holds five questions with their answers (three "predict" drills with new numbers, one Parsons problem, one diff). The Day 1 notes of `course-assumes` say where it is. It stays a self-check without marks.
- Day 2: the slides `retry-after` and `backoff-and-jitter` are gone, because AE-203 teaches the wait after one failed call. The recap line of `retries-multiply` now holds the whole rule: what to retry, exponential backoff and the Retry-After header. What a service should answer when its model limits it moved to the notes of `map-errors-once`.
- Day 2: jitter is new in this course, so it stays. `one-layer-retries` defines it, with the measured effect (18 retries in the busiest 10 ms, not 100).

## 2027.6.0 (2026-12-20)

The course promises only what it holds. No lab code, check, data, checkpoint key or practice-question key changed.

- Assessment: the exit check is no longer promised, because the course holds no paper for it. The assessed AI-off checkpoint of Day 1 (Lab 1.1, with its marking guide) stays and carries the whole 25% that it shared with the exit check; the capstone stays at 55% and the live defence at 20%. The pass rule does not change.
- Corrected: the notes of `ai-off-tutor-full` (Day 1) no longer say that the weights and the policy come from the course definition, which does not hold them. The notes of the capstone `rubric` give the same three weights.
- Pre-work: the entry quiz on the code-reading drills stays, as a self-check without marks.

## 2027.5.0 (2026-12-20)

Corrections: statements that disagreed with the labs' own results or with a standard. No lab code, check, data, checkpoint key or practice-question key changed.

- Day 1: the notes of `from-request-to-shell` said the label deletes the working folder; `rm` refuses to remove "." itself, so they now say that a second command runs and that another label could delete files.
- Day 2: the recap on `meet-booking-assistant` (and the notes of Day 1 `next`) gave the model client a retry; it has a timeout and sends each call once until session 4.
- Day 3: the streamed reply has 11 pieces, not 12 (`a-stream-sends-pieces`, lab 3.3). A third of the requests repeat, and only some of those in another case or spacing (`the-same-request-twice`, lab 3.3). The blank request of lab 3.1 is dead at its first 400, which is its fifth attempt (`dead-letter`, lab 3.1).
- Day 4: the legacy parser answers "other" for the purpose of an Arabic request and leaves only hours and attendees empty (`disagreement-is-not-a-verdict`). The SAR 45 of ticket 0412 holds for the padel court (`roll-back-or-fix-forward`, lab 4.4). The history since v1.4.0 also touches a docstring in `audit.py`, and the change in `auth.py` is a docstring (`when-rollback-is-unsafe`, lab 4.4).
- Lab 2.4: the page now gives the threshold the check uses, 185 of 200, so a budget of 5% (189) passes too.
- Pre-work answer D1 and a comment in `labs/kit/features.py`: the regression is the one of lab 4.4, not 4.2.

## 2027.4.0 (2026-12-20)

Speaker notes only: four questions that the section slide had already answered now ask for something the room has not seen. No slide text, lab, data, checkpoint key or practice-question key changed.

- Day 3 session 4: `a-secret-is-not-a-setting` asks what a place for the key must offer that a file in the repository cannot; `where-keys-leak` asks for a guess at the number of copies of a key.
- Day 4 session 4: `ticket-0412` asks what goes wrong if the room debugs first; `roll-back-or-fix-forward` asks which conditions in the table the ticket meets, and which is missing.

## 2027.3.0 (2026-12-16)

Pacing and terms: the slides now introduce each standard term where the course teaches or first needs it, recall what the prerequisites taught in one line, and reveal results after the room has predicted them. No lab step, data, solution, capstone brief, checkpoint key or practice-question key changed.

- Added: `course-map` (day 1, after the agenda), the whole course map, and `course-assumes` (day 1, before session 1), a five-line recap of what the course assumes (coding agent, pull request, status code, secret, personal data), each line a fragment. The agenda now comes before the case study.
- Recaps: one-line recap callouts where an assumed idea is first needed: pin and lock file (day 1), retry (day 2 opening), gateway, schema and exponential backoff (day 2), rotation (day 3), pipeline, continuous integration and flaky (day 4), regression (day 4). Retrying one call is recalled, not taught again; day 2 session 4 teaches what happens when every layer retries.
- Terms: 63 terms in the `terms` list of `course.json`, each with one `<dfn>` on the slide that teaches or first needs it, among them contract, acceptance criterion, property, risk tier, static scanner, command injection, dependency audit, client error, server error, request id, deadline, deadline propagation, cancellation, retry storm, idempotent, jitter, retry budget, asynchronous job, durable queue, idempotency key, at least once, dead letter, rate limit, batch endpoint, keep-alive, connection pool, cache, hit, cache key, stream, time to first byte, buffering, secret store, redact, stub, contract check, alias, required check, facade, strangler fig, shadow traffic, roll back, fix forward and bisection. Earlier uses were reworded in plain words, including the day overview, the "next" slides and the day openings.
- Headings and labels: result-first headings on predict-then-reveal slides became questions or neutral statements, with the result in a later fragment; lab-step kickers name the idea instead; no kicker, slide label or section label names a term before its slide or repeats the slide label; checkpoint slides drop their "Checkpoint" label (five take a short label of their own).
- Fragments: every slide with three or more points, a flow, a comparison or a result to predict reveals in speaking order (at most five presses); the notes of every such slide say what each press shows. On tables and figures the room predicts row by row, the subject stays visible and only the answer cells are revealed. Speaker notes no longer ask the trainer to rely on another course.
- Labs and questions (text only): lab 1.1 "pin it with a unit test" became "guard it"; the lab 1.3 stretch names its two tools as those of session 4; lab 2.1 says "fake model" instead of "stub"; lab 4.1 takes its key from a secret store; lab 4.2 no longer starts from the pipelines of FN-102. Four practice questions use plain words for flaky, pipeline, rotate and redaction before the course introduces them; their keys are unchanged.

## 2027.2.0 (2026-12-15)

Track alignment: the course becomes "Software Engineering and Integration for AI Services" («هندسة البرمجيات والتكامل لخدمات الذكاء الاصطناعي»). Reading code, tests, review, security, the pipeline and debugging stay; agent internals and agent configuration leave; two days of service-side integration arrive. AE-203 (the client side of one model call) is now a prerequisite.

- Kept, compressed: Day 1 "Reading code by hand" (the AI-off checkpoint, Lab 1.1), "Tests as the contract" (Lab 1.2, one property-test slide), "Reviewing generated code by risk" (Lab 1.3) and "Securing generated code" (Lab 1.4, with a licence check).
- Changed: continuous integration is Day 4 session 2, built on FN-102 and aimed at installing from the lock file (Lab 4.2); debugging a regression is Day 4 session 4, "roll back, then debug" (Lab 4.4).
- Added: Day 2, the HTTP contract and status semantics, validating model output before it is written, deadlines, timeouts and cancellation, and retries with backoff, jitter and a retry budget; Day 3, durable queues and asynchronous jobs, batch endpoints, rate limits and keep-alive pools, caching by input and streaming through a gateway, and configuration and secrets at run time; Day 4, stubs and contract checks against the hosted model, and migration behind a facade. Ten new labs (2.1 to 3.4, 4.1, 4.3) on the booking assistant, with a stand-in model that runs on the participant's laptop and checks in `lab.py`.
- Removed: how a coding agent works, from request to specification (AE-311 owns it), plans for an agent, context files, skills and hooks, executing in small steps, agent permissions, property-based and mutation testing as a session, explaining a change, team rules for agent use, and the supplied repositories of the old capstone.
- Changed: all seven outcomes. The capstone hardens one model-backed integration; rubric: contract and validation 20, deadlines, retries, queues and limits 25, caching, configuration and secrets 15, tests, contract checks and pipeline 25, measured evidence and the defence 15.
- Questions: 26 new practice questions in `assessments/bank.json`; 22 kept, their options evened out in length.
- Sources: a new group, Integration engineering (RFC 9110, RFC 6585, RFC 9111, JSON Schema, gRPC deadlines, the Amazon Builders' Library on retries and jitter, the OpenAI, Claude and Vertex AI guidance on which errors to retry, the SRE book on cascading failures, the IETF idempotency-key draft, server-sent events, nginx proxy buffering, the Twelve-Factor App, the OWASP secrets and logging cheat sheets, Fowler's Strangler Fig and Contract Test, uv locking and syncing).
