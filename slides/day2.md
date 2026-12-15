---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.2.0"
deck: "day2"
day: 2
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/slides/day2.html"
---

# Software Engineering and Integration for AI Services

## Day 2: Contracts, deadlines and retries

What a caller may rely on, what is written to the database, and how one slow or failing model call is contained

#### [day2#title] Contracts, deadlines and retries

*SDAIA Academy · Software Engineering and Integration for AI Services*

Day 2: What a caller may rely on, what is written to the database, and how one slow or failing model call is contained

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-204

#### [day2#review-day-1] What should the reviewer decide?

*Review of Day 1*

**Question:** An agent's pull request changes the late-cancellation rule and edits an existing test from 24 to 48 hours of notice. Tests and scan are green. What should the reviewer decide?

- A. Merge: the gate is green
- B. Rerun the pipeline to rule out a flaky pass
- C. Revise, high tier: the contract moved and needs the product owner
- D. Revise, low tier: one rule and one test changed

#### [day2#meet-booking-assistant] The booking assistant turns a request in people's words into a draft booking

*Today*

1. **Callers** the citizen portal and the staff app
2. **The booking assistant** an HTTP service with a SQLite store
3. **Hosted model** reads Arabic or English requests

- **A stand-in model.** On your laptop, no key, the same answer every time, a real model's mistakes on a fixed share.
- **Faults on purpose.** Slow, down, rate-limited, changed. `tools/measure.py` measures before and after.

#### [day2#agenda] Contracts, deadlines and retries

*Today*

- **Session 1 · HTTP contracts and status semantics**: What a caller may do with each status code, error bodies without internals, and ids in every answer
- **Session 2 · Validating model output before it is written**: A schema check before the database, one repair with the errors, a review queue, versions on every row
- **Session 3 · Deadlines, timeouts and cancellation**: One deadline passed down every hop, timeouts taken from the time left, no work after the caller has gone
- **Session 4 · Retries, backoff and retry budgets**: What to retry, backoff with jitter, one retrying layer, and a budget against retry storms

### Session 1: HTTP contracts and status semantics

#### [day2#s1] HTTP contracts and status semantics

*Session 1*

- Map each failure to a status that tells the caller to fix the request or try again later
- Return error bodies with a request id and no stack trace or secret
- Return the request id and the model and prompt versions with every answer

#### [day2#callers-branch-on-status] Callers write code against your status codes, not your intentions

*The contract*

| Class | Means | The caller's code does |
| --- | --- | --- |
| 2xx | Done | Uses the body |
| 4xx | Your request is wrong | Shows what to fix; only a 429 is resent unchanged, after a wait |
| 5xx | Our side failed | Tries later, or reports the request id |

> **What goes wrong.** A 500 for a bad request invites useless retries; a 400 for an outage makes callers give up.

#### [day2#everything-is-500] Today the booking assistant answers 500 to almost everything, with its stack trace

*Lab 2.1, before*

| Case | Status today |
| --- | --- |
| Body is not JSON | 500 and a Python traceback |
| No text | 500 and a traceback |
| Text of 2,500 characters (limit 2,000) | 201: accepted |
| Unknown draft id | 500 and a traceback |
| Model down | 500, no Retry-After |
| Model too slow | 500 |

> **Measured.** 0 of 8 contract cases pass; valid answers carry no request id and no versions.

#### [day2#client-errors] Most 4xx answers say: change the request before you send it again

*Client errors*

- **400 Bad Request.** The body is not JSON, or not a JSON object.
- **422 Unprocessable Content.** Valid JSON that breaks a rule: the text is missing, empty or over 2,000 characters.
- **404 Not Found.** No draft with that id.

> **Check early.** Refuse a bad request before the model call: it costs nothing and tells the caller exactly what to fix.

#### [day2#server-faults] A 5xx says our side failed; only two of them say wait and try again

*Server faults*

| Status | When the booking assistant answers it | Retry? |
| --- | --- | --- |
| 500 Internal Server Error | A bug of ours | No: we fix it |
| 502 Bad Gateway | The model refused our call (expired key) | No: we fix it |
| 503 Service Unavailable | The model is down or limits us | Yes, after Retry-After |
| 504 Gateway Timeout | The model did not answer in time | Yes, later |

#### [day2#map-errors-once] Sort every failure into a status in one handler

*One place for the mapping*

```python
# file: src/booking/assist/service.py
try:
    status, headers, body = self.route(method, path, raw, headers)
except ApiError as error:         # our own checks: 400, 404, 422
    status = error.status
except ModelUnavailable as error: # 429, 500, 502, 503 from the model
    status, headers = 503, {"Retry-After": wait_of(error)}
except ModelTimeout:
    status = 504
except ModelRejected:
    status = 502
except Exception:
    log.exception("request %s failed", request_id)
    status = 500
```

#### [day2#retry-after] Retry-After turns the caller's guess into a schedule

*503 with a schedule*

- The header gives seconds, or a date: `Retry-After: 2`
- The model sends one with its 429 or 503; pass its value on, do not invent your own
- A well-behaved caller waits at least that long before the next attempt
- Without it, every caller picks a number, and most pick one second

#### [day2#error-bodies] An error body says what to do, and nothing about our insides

*What an error body holds*

```json
// file: answer
{
  "error": "text_too_long",
  "message": "2500 characters; the limit is 2000",
  "request_id": "req-5f2c91a04be3"
}
```

- A code for programs, a sentence for people, the request id for support
- The stack trace goes to the log, under that id
- Never a trace, a path, SQL or a key in the body

#### [day2#request-and-version-ids] Every answer carries a request id and the versions that produced it

*Traceability*

- **request_id.** The caller's `X-Request-Id`, or a new one; in header and body, and sent to the model.
- **model_version.** The version that answered, from the model's reply: `m-2026-09`.
- **prompt_version.** The instructions the booking assistant sent: `p-3`.

> **Three weeks later** draft 4117 is reported wrong: three ids find the log, the model and the prompt.

#### [day2#check-expired-key] What should the booking assistant answer the staff app?

*Checkpoint*

**Question:** The booking assistant's model key has expired, so the model answers 401. The staff app sends a valid request. What should the booking assistant answer?

- A. 502 Bad Gateway, with a request id; the details in the log
- B. 401 Unauthorized, so the cause is visible to the caller
- C. 422 Unprocessable Content, because the request was not processed
- D. 503 Service Unavailable with Retry-After: 2

#### [day2#lab-2-1] A contract the callers can rely on

Lab 2.1 · 25 min

Make the booking assistant's endpoint pass eight contract cases: client errors as 4xx, server faults as 5xx with Retry-After, no stack traces, and version identifiers in every answer.

[D2_1_contract_callers_rely.html](https://sdaiaacademy.github.io/ae-204/labs/D2_1_contract_callers_rely.html)

- [ ] Start the lab and run the contract cases (4 min)
- [ ] Read each failure: status, body and headers (4 min)
- [ ] Map each error to its status in the handler (8 min)
- [ ] Add the request id and the version fields (5 min)
- [ ] Run the cases again, check and commit (4 min)
- [ ] ✱ Stretch: Add the case of a model that answers 429 to the booking assistant, and decide what it answers its own caller

### Session 2: Validating model output before it is written

#### [day2#s2] Validating model output before it is written

*Session 2*

- Validate model output against a schema before any write
- Repair once with the validation errors, then route what still fails to people
- Record the request, model and prompt versions with every stored row

#### [day2#the-write-is-the-boundary] AE-203 checked model output for one caller; here the database is the boundary

*Recall, then go further*

- **AE-203, client side.** A schema for the output, the validation error as a repair prompt, a person as the fallback.
- **AE-204, service side.** The check guards every write, the rule lives in one place, every row records its versions.

#### [day2#nine-invalid-rows] Today 9 of 120 drafts in the table are invalid, and nothing says so

*Lab 2.2, before*

| The model's mistake | Drafts | Example |
| --- | --- | --- |
| Date written day first | 3 | `"06/12/2026"` |
| Attendees in words | 4 | `"about 5"` |
| Venue not found | 2 | `null` |

> **And** all 120 rows lack the request id and the versions, so nobody can trace them.

#### [day2#bad-rows-fail-late] A bad row fails later, far from its cause

*Why at the write*

1. **Model** answers `"about 5"`
2. **Drafts table** accepts any JSON
3. **Staff app** lists the draft
4. **Pricing** fails on a number that is text

> **Rule.** Check at the last point you control before the write. After it, every reader of the table must defend itself.

#### [day2#schema-in-one-place] One function decides what may be written

*The schema*

```python
# file: src/booking/assist/schema.py
KEYS = ("venue_id", "date", "start_hour", "hours", "attendees", "purpose")

def check(draft) -> list[str]:
    """Every problem with the draft; [] when it may be written."""
```

- Exactly six keys: a missing one and an extra one both fail
- Types and ranges: hours a whole number, 1 to 12; `True` is not one
- A real date, YYYY-MM-DD; venue and purpose from closed lists

#### [day2#validate-repair-review] Check, repair once, then write a draft or a review entry

*Before every write*

```python
# file: src/booking/assist/extract.py
draft, problems = parse(content)        # JSON, then schema.check
if problems:                            # one more call, with the errors
    reply = self.client.chat(repair_messages(content, problems))
    draft, problems = parse(content_of(reply))
if problems:
    self.store.save_review(text, customer, content, problems, **versions)
else:
    self.store.save_draft(text, customer, draft, **versions)
```

#### [day2#one-repair-pays] One repair recovers 7 of 9; the other 2 go to people

*Lab 2.2, after*

- **0** invalid drafts written
- **2** in the review queue
- **129** model calls for 120 requests

> **Cost.** 9 repair calls, 7.5% more calls. Both missing venues stay missing: some mistakes a model repeats when told.

#### [day2#review-queue] What still fails goes to people, with the reason

*The path for the rest*

- The review row keeps the request, the raw answer and the problems
- Staff see "venue_id must be one of V-01 to V-10" beside the request
- The caller gets 201 with status `review`: accepted, not yet a draft
- Watch the review rate: a jump means a model or prompt change

#### [day2#versions-on-every-row] Each row records the request, the model and the prompt that made it

*Every stored row*

| request_id | model_version | prompt_version | status |
| --- | --- | --- | --- |
| `R-0071` | `m-2026-09` | `p-3` | draft |
| `R-0086` | `m-2026-09` | `p-3` | review |

> **Then** "Did prompt p-4 raise the review rate?" is a query, not an investigation.

#### [day2#valid-is-not-right] Valid in shape is not right in content

*Limits of a schema*

- **Passes the schema.** 45 people in venue V-09, which holds 35. Every field has the right type and range.
- **Caught by a business check.** Capacity, opening hours, closures: rules that need the booking service's data. They run after the schema.

#### [day2#check-repair-load] How many calls, and how many review rows?

*Checkpoint*

**Question:** The booking assistant gets 400 requests a day. The model's first answer fails the schema for 24 of them. One repair call fixes 18 of those 24. How many model calls a day, and how many rows reach the review queue?

- A. 400 calls; 6 review rows
- B. 424 calls; 6 review rows
- C. 424 calls; 24 review rows
- D. 448 calls; 6 review rows

#### [day2#lab-2-2] Nothing invalid reaches the table

Lab 2.2 · 25 min

Run 120 booking requests through the extractor, count the invalid rows written today, then add validation, one repair and a review queue until none is written.

[D2_2_nothing_invalid_reaches.html](https://sdaiaacademy.github.io/ae-204/labs/D2_2_nothing_invalid_reaches.html)

- [ ] Run the 120 requests and count the invalid rows (4 min)
- [ ] Write the schema check (7 min)
- [ ] Add one repair call that sends the errors back (6 min)
- [ ] Send what still fails to the review queue (4 min)
- [ ] Measure again, check and commit (4 min)
- [ ] ✱ Stretch: Find the requests whose drafts are valid in shape and still wrong for the venue, and say which check would catch them

### Session 3: Deadlines, timeouts and cancellation

#### [day2#s3] Deadlines, timeouts and cancellation

*Session 3*

- Set each call's timeout from the time left before the caller's deadline
- Pass the deadline to the next service in a header
- Stop work and writes that the caller can no longer use

#### [day2#timeout-and-deadline] A timeout is per call; a deadline is for the whole request

*Two different limits*

- **Timeout.** How long one hop waits for one call. The booking assistant waits up to 5 seconds for the model.
- **Deadline.** The moment the caller stops caring. The portal gives up after 800 milliseconds.

> **What goes wrong.** A chain of fixed timeouts keeps working long after its caller has gone.

#### [day2#chain-outlives-caller] The portal gave up at 800 ms; the booking assistant wrote the draft at about 1,650 ms

*Lab 2.3, one slow request*

- 0 ms: the portal sends the request, and waits 800 ms
- 0 ms: the booking assistant calls the model with its own 5-second timeout
- 800 ms: the portal gives up and shows "try again"
- 1,650 ms: the model answers; the booking assistant writes a draft
- after: nobody receives it

#### [day2#orphan-work] Work after the caller has gone is paid for and wasted

*Lab 2.3, before*

- **6** of 24 callers got nothing in time
- **6** drafts no caller received
- **~5.5 s** of model time after give-up

> **Under load** this is how an overload feeds itself: capacity goes to requests that can no longer succeed.

#### [day2#pass-the-deadline-down] Pass the time left to the next hop, not your own timeout

*Deadline propagation*

1. **Portal** `X-Deadline-Ms: 800`
2. **Booking assistant** 790 left, keeps 100 to answer
3. **Model** `X-Deadline-Ms: 690`, stops at 690

- Send a duration, not a clock time: two machines' clocks differ
- Each hop turns it into a moment on its own clock when the request arrives

#### [day2#budget-from-time-left] Each call's timeout comes from the time left

*The rule*

```python
# file: the rule
budget = min(own_timeout, time_left - margin)
if budget < minimum_useful:
    answer 504 now                 # do not start what cannot finish
```

| Time left | Margin | Own timeout | Budget |
| --- | --- | --- | --- |
| 790 ms | 100 ms | 5,000 ms | 690 ms |
| 250 ms | 100 ms | 5,000 ms | 150 ms: under 200, answer 504 |

#### [day2#deadline-in-the-handler] Read the header, derive the timeout, send the rest on

*In the handler*

```python
# file: src/booking/assist/service.py
deadline = Deadline.from_header(headers.get("x-deadline-ms"))
budget = min(self.settings().timeout_s, deadline.left() - MARGIN_S)
if budget < MIN_USEFUL_S:
    return 504, {}, {"error": "deadline_exceeded"}
result = self.extractor.run(
    text, customer, timeout_s=budget, deadline=deadline,
    headers={"X-Deadline-Ms": str(int(budget * 1000))})
```

#### [day2#no-write-after-deadline] Check the deadline again before you write

*Cancellation*

- Too little time left to write and reply: write nothing, answer 504
- The model stops at the deadline it was given: cancellation travels down with the header
- A Python thread cannot be killed from outside; each hop stops itself

#### [day2#deadline-after] The same 24 requests: fast 504s instead of silence, and nothing orphaned

*Lab 2.3, after*

| Measure | Before | After |
| --- | --- | --- |
| Answered 201 | 18 | 18 |
| Nothing in time / 504 | 6 / 0 | 0 / 6 |
| Drafts no caller received | 6 | 0 |
| Model time after give-up | ~5.5 s | 0 |

#### [day2#check-budget] What timeout should the model call get?

*Checkpoint*

**Question:** The portal sends `X-Deadline-Ms: 900`. The booking assistant spends 120 ms on checks before the model call. It keeps a margin of 100 ms, and its own model timeout is 5 seconds. What timeout should the model call get?

- A. 5,000 ms
- B. 800 ms
- C. 780 ms
- D. 680 ms

#### [day2#lab-2-3] One deadline down the chain

Lab 2.3 · 25 min

Measure abandoned requests and orphan drafts when every hop keeps its own fixed timeout, then pass the caller's deadline down the chain and measure again.

[D2_3_one_deadline_down.html](https://sdaiaacademy.github.io/ae-204/labs/D2_3_one_deadline_down.html)

- [ ] Run the chain with slow model calls (4 min)
- [ ] Find the hop that outlives its caller (4 min)
- [ ] Read the deadline header and derive the timeout (8 min)
- [ ] Skip the call and the write when time has run out (5 min)
- [ ] Measure again, check and commit (4 min)
- [ ] ✱ Stretch: Give the model call a share of the time left instead of all of it, and measure what changes

### Session 4: Retries, backoff and retry budgets

#### [day2#s4] Retries, backoff and retry budgets

*Session 4*

- Retry only failures that may pass on a later attempt
- Spread retries with exponential backoff and jitter
- Cap retries with a budget and calculate the load they add

#### [day2#retries-multiply] Three layers of 4 attempts make 64 model calls per request

*Lab 2.4, before*

1. **Portal** 4 attempts
2. **Booking assistant** 4 attempts each
3. **Client** 4 attempts each
4. **Model** 4 × 4 × 4 = 64

> **Measured.** In an outage, 20 requests became 1,280 model calls: 64 times the load, at the moment the model is weakest.

#### [day2#retry-what-may-pass] Retry what may pass next time; never what the model rejected

*Which failures*

| Failure | Retry? |
| --- | --- |
| 429, 500, 502, 503 from the model | Yes, after Retry-After or a backoff |
| 504, a timeout, a dropped connection | Yes, if the deadline leaves room |
| 400, 401, 404, 422 | No: the same request gets the same answer |

> **Measured.** 10 rejected requests cost 640 calls before the fix, 10 after.

#### [day2#safe-to-repeat] Retry a write only when a repeat is harmless

*Before retrying a write*

- **The danger.** A POST timed out. It may have succeeded. Sending it again may create a second draft.
- **The precondition.** Reads are safe to repeat. A write is safe when the server recognises the repeat: an idempotency key, which Day 3 adds.

#### [day2#backoff-and-jitter] Exponential backoff spaces retries; jitter spreads them apart

*When to retry*

```python
# file: full jitter
wait = min(cap, base * 2 ** (retry - 1))   # 100, 200, 400 ms ... cap 2 s
sleep(random.uniform(0, wait))
```

| Item | Value |
| --- | --- |
| No jitter: retries in the busiest 10 ms | 100 |
| Full jitter | 18 |

#### [day2#one-layer-retries] Let one layer retry: the one that sees the failure

*Where to retry*

| Layer | Before | After |
| --- | --- | --- |
| Portal | 4 | 1 |
| Booking assistant | 4 | 1 |
| Model client | 4 | 3, with backoff and jitter |

The client sees the model's status and its Retry-After; the layers above see only "it failed".

#### [day2#retry-budget] A retry budget caps retries as a share of requests

*How many retries in total*

- Rule in the lab: retries at most 10% of requests, and at least 2
- Outage: 20 requests make 22 calls, not 60
- Partial failure, 1 call in 10: 198 of 200 succeed with 220 calls
- The price: 2 requests a retry could have saved

#### [day2#calculate-the-load] Calculate what an outage sends to the model

*Before you choose the numbers*

| 50 requests a second, model down | Calls a second |
| --- | --- |
| Three layers, 4 attempts each | 3,200 |
| One layer, 3 attempts | 150 |
| One layer, 3 attempts, 10% budget | 55 |

#### [day2#retry-within-deadline] A retry must fit before the caller's deadline

*Retries meet deadlines*

- Compare the wait with the time left before sleeping
- Retry-After 2 s with 600 ms left: answer 503 with Retry-After now
- The caller knows its own deadline; it decides whether to return

#### [day2#check-retry-load] How many calls reach the failing model?

*Checkpoint*

**Question:** The portal tries each request 4 times, the booking assistant 3 times and the model client 3 times. The model is down and 10 requests a second arrive. How many model calls a second reach it?

- A. 70 calls a second
- B. 100 calls a second
- C. 360 calls a second
- D. 640 calls a second

#### [day2#lab-2-4] Stop the retry storm

Lab 2.4 · 25 min

Measure how three layers of retries multiply the calls to a failing model, then retry at one layer with backoff, jitter and a budget, and measure again.

[D2_4_stop_retry_storm.html](https://sdaiaacademy.github.io/ae-204/labs/D2_4_stop_retry_storm.html)

- [ ] Run the outage and count the model calls (4 min)
- [ ] Calculate the multiplier by hand (3 min)
- [ ] Retry only retryable statuses, at one layer (6 min)
- [ ] Add backoff with jitter and a retry budget (7 min)
- [ ] Measure again, check and commit (5 min)
- [ ] ✱ Stretch: Run the partial-failure scenario with a budget of 5% and of 20%, and explain the difference in successful requests

#### [day2#wrap-up] Three things to keep

*Day 2 · wrap-up*

- **Statuses are instructions.** 4xx: fix the request. 5xx: our fault; 503 says when. Ids in every answer.
- **Check before you write.** A schema in one place, one repair, a review queue, versions on every row.
- **One deadline, one retrier.** Pass the time left down; retry at one layer with backoff, jitter and a budget.

#### [day2#next] Day 3: outages, load and configuration

*Next*

Tomorrow the model is down for minutes, not seconds, and requests wait in a durable queue. Then a rate limit, a cache, a gateway that holds back a stream, and a key rotated while the service runs.
