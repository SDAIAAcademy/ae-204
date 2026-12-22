---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.7.0"
deck: "day3"
day: 3
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/slides/day3.html"
---

# Software Engineering and Integration for AI Services

## Day 3: Outages, load and configuration

Keeping work through an outage, staying inside a provider's limits, reusing what was already computed, and changing settings and secrets without a restart

#### [day3#title] Outages, load and configuration

*SDAIA Academy · Software Engineering and Integration for AI Services*

Day 3: Keeping work through an outage, staying inside a provider's limits, reusing what was already computed, and changing settings and secrets without a restart

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-204

#### [day3#review-day-2] How many calls reach the model?

*Review of Day 2*

**Question:** During a model outage, the portal, the booking assistant and its model client each try a failing call 3 times, with no retry budget. 50 requests arrive. How many calls reach the model, and what is the better design?

- A. 150 calls; add jitter to every layer
- B. 50 calls; each layer counts the request once
- C. 1,350 calls; let only the client retry, with backoff and a budget
- D. 1,350 calls; raise the timeout so fewer calls fail

#### [day3#four-pressures] Four pressures on a working service, one mechanism each

*The day at a glance*

1. **Outage** keep the work until the model returns
2. **Limits** group, pace and reuse connections
3. **Repeats** reuse answers; send long ones in pieces
4. **Change** settings and keys read while running

> **Every lab measures twice.** `tools/measure.py` runs the same faults before and after your change.

#### [day3#agenda] Outages, load and configuration

*Today*

- **Session 1 · Queues and asynchronous jobs**: Work accepted while the model is down: a durable queue, 202 and a job id, safe reruns, dead letters
- **Session 2 · Batch endpoints, rate limits and connection pools**: Items per request against requests per second, pacing under a limit, and reused connections
- **Session 3 · Caching by input, and streaming through a gateway**: Cache keys with the model and prompt versions, what never to cache, and gateways that hold back streams
- **Session 4 · Configuration and secrets at run time**: Settings read while running, secrets from a store, rotation without a restart, no secret in logs

### Session 1: Queues and asynchronous jobs

#### [day3#s1] Queues and asynchronous jobs

*Session 1*

- Accept work into a durable queue and answer 202 with a job id
- Make the worker safe to run twice for the same job
- Move jobs that keep failing to a dead-letter state that people can see

Course map: Day 3 of 4, session 1 of 4

#### [day3#when-the-model-is-down] When the model is down, a call that waits can only fail

*A dependency outage*

- Day 2 made the failure honest: 503 with `Retry-After`
- The resident still has to come back and type the request again
- Most booking requests can wait minutes. None should be lost

- **Change the promise.** Not "here is your draft", but "we have your request, and it will be read": an asynchronous job, done after the answer.

#### [day3#accept-now-work-later] Answer 202 with a job id, and let a worker, a background process, do the work

*Asynchronous jobs*

```http
// file: terminal
POST /v1/jobs
Idempotency-Key: R-0412
{"text": "Book V-07 on 2026-11-03 ...",
 "customer": "C-0412"}

HTTP/1.1 202 Accepted
Location: /v1/jobs/J-0007
{"job_id": "J-0007", "status": "queued"}
```

- **202** means accepted, not done
- The caller polls, asking again and again: `GET /v1/jobs/J-0007`
- Status: `queued`, `done` or `dead`

#### [day3#memory-is-not-a-queue] Where should waiting jobs live: in memory, or in a table?

*Measured*

| 30 jobs, an outage, a restart | In memory | Table with a key |
| --- | --- | --- |
| Duplicate drafts (3 resends) | 3 | 0 |
| Lost of 25, after the restart | 25 | 0 |
| Jobs given up for good | 0 | 1 |

> **A 202 is a promise.** A dictionary in one process cannot keep it.

#### [day3#a-job-is-a-row] A durable queue keeps each job as a row, written before the 202

*Keeping the work*

**queued** `next_at` says when it is due → **done** with the id of its draft → **dead** with its last error

- A failure adds one to `attempts` and moves `next_at` later
- Any worker, after any restart, takes the rows that are due

#### [day3#the-portal-sends-it-twice] The portal will send the same request twice; a key makes it one job

*One request, many posts*

- The portal times out and sends again. Its first post may have arrived
- An idempotency key, in the `Idempotency-Key` header, names the request, not the attempt
- A key seen before returns the first job's id: no second job

- **Without it.** Lab 3.1: 8 posts for 5 requests made 8 drafts. Staff see one booking request twice.

#### [day3#at-least-once] Follow job J-0031 through the worker

*Workers fail too*

- run: job J-0031 calls the model
- write: draft saved
- crash: before the job is marked done
- restart: J-0031 is still queued, and runs again

> **Make the second run harmless.** A queue delivers at least once: a job may run twice. Key the draft on the job id: a repeat replaces it or skips.

#### [day3#backoff-per-job] The waits and the attempt limit decide which outage a job survives

*Waiting between attempts*

| Attempt that fails | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Wait before the next (s) | 2 | 4 | 8 | 16 | dead |

- Five attempts doubling from 2 s cover about 30 s of outage
- For outages of an hour: cap the wait, allow more attempts

#### [day3#dead-letter] A job that will never succeed becomes a dead letter: stop, and show it to people

*Jobs that never succeed*

- **Dead at once.** The model refused the request (a 4xx). Lab 3.1: the blank request, at its first 400.
- **Dead after N attempts.** The fifth failure in a row.

> **Dead letters are a list, not a bin.** Staff can see it, an alert counts it, and a named role empties it.

#### [day3#check-job-resend] What should the second post get?

*Checkpoint*

**Question:** The portal posts a booking request to `/v1/jobs`, gets no answer within its 10-second timeout, and posts it again with the same `Idempotency-Key`. The first post had been stored. What should the booking assistant answer?

- A. 202 with a new job id, so the request is read twice
- B. 202 with the first job's id, and no second job
- C. 409 Conflict, so the portal learns it made an error
- D. 503 with Retry-After until the first job is done

#### [day3#lab-3-1] Keep every request through an outage

Lab 3.1 · 25 min

Send 30 requests, 25 of them while the model is down, and restart the worker halfway; count lost and duplicated requests with an in-memory queue, then with a durable one.

[Open the lab](https://sdaiaacademy.github.io/ae-204/labs/D3_1_keep_every_request.html)

- [ ] Run the outage with the in-memory queue (4 min)
- [ ] Store jobs in a table with a status (8 min)
- [ ] Add an idempotency key to each job (5 min)
- [ ] Stop after five attempts in a dead-letter state (4 min)
- [ ] Measure again, check and commit (4 min)
- [ ] ✱ Stretch: Show the dead-letter jobs to the staff app and decide who empties that queue

### Session 2: Batch endpoints, rate limits and connection pools

#### [day3#s2] Batch endpoints, rate limits and connection pools

*Session 2*

- Choose between single calls and a batch endpoint from the limits and the deadline
- Pace calls to stay under a provider's rate limit
- Reuse connections and count what each new connection costs

Course map: Day 3 of 4, session 2 of 4

#### [day3#the-nightly-recheck] The nightly re-check must finish; nobody waits for it

*Work nobody waits for*

- Each night: ask the model again about 100 stored requests
- The staff read the results in the morning
- The same key serves the daytime service

- **The provider's limits.** A rate limit caps the requests one key may send: here 20 a second. A batch endpoint takes many texts in one request: up to 50.

#### [day3#a-limit-answers-429] Past the limit, the provider answers 429 and says when to come back

*Past the limit*

```http
// file: terminal
HTTP/1.1 429 Too Many Requests
Retry-After: 1
{"error": {"type": "rate_limit", ...}}
```

- Lab 3.2: 8 threads, one call per text
- 19 to 40 of 100 refused, by laptop speed
- Those texts get no answer

> **Retrying a 429 at once** adds load exactly when the limit is reached.

#### [day3#limit-arithmetic] Work out the requests per second first

*Before you write code*

- **5 s** 100 single calls at the full 20 per second
- **10/s** half the limit, so daytime traffic still fits
- **2** requests for 100 texts in batches of 50

#### [day3#batch-or-single] Batches for work nobody waits for, single calls for a person

*Choosing*

|  | Single call | Batch of 50 |
| --- | --- | --- |
| Use for | the counter, the portal | nightly and bulk jobs |
| Time | one item | the slowest batch |
| One bad item | one error | an error per item, in the answer |

#### [day3#a-new-connection-costs] Every new connection pays for handshakes before the first byte

*Connection setup*

**TCP** one round trip → **TLS** one or two more → **Request** at last

- The stand-in charges 30 ms per new connection
- Lab 3.2: 100 connections, 3.0 s of setup for 100 calls
- Keep-alive holds a connection open for the next request, so setup is paid once

#### [day3#keep-alive-made-it-worse] Three ways to send 100 texts: what happens to the refusals?

*Measured three ways*

| 100 texts | One per text | + keep-alive | Batches, paced |
| --- | --- | --- | --- |
| Requests | 100 | 100 | 2 |
| Connections | 100 | 8 | 1 |
| Refused (429) | 19 to 40 | about 80 | 0 |
| Seconds | 3 to 4.7 | 0.4 to 1.6 | 0.4 |

#### [day3#pace-under-the-limit] Send at a steady rate under the limit, not as fast as you can

*A steady rate*

```python
# file: pacing
gap = 1 / PER_SECOND          # 10 per second: 0.1 s
for chunk in chunks(texts, 50):
    began = time.monotonic()
    send(chunk)
    time.sleep(max(0, gap - (time.monotonic() - began)))
```

> **On a 429 anyway:** wait `Retry-After`, then go on at the same pace.

#### [day3#pools-for-the-service] One client per process, with a connection pool: a few kept-alive connections it reuses

*The daytime service*

- Never create a client per request: each one opens new connections
- A pool with a maximum size caps how many calls run at once
- Close idle connections before the provider does

#### [day3#check-nightly-plan] Which plan fits the limit?

*Checkpoint*

**Question:** The re-check must cover 3,000 requests. The provider allows 20 requests per second per key, shared with the daytime service, and batches of up to 50 texts. Which plan finishes and leaves room for daytime traffic?

- A. 3,000 single calls from 20 threads, retrying each 429 at once
- B. 3,000 single calls at 20 per second, done in 150 seconds
- C. One batch of 3,000 texts over a new connection
- D. 60 batches of 50 texts at no more than 10 requests per second

#### [day3#lab-3-2] The nightly re-check of 100 requests

Lab 3.2 · 25 min

Re-check 100 stored requests one call at a time, then over one reused connection and through the batch endpoint, and compare refusals, connections and time.

[Open the lab](https://sdaiaacademy.github.io/ae-204/labs/D3_2_nightly_recheck_requests.html)

- [ ] Run the re-check and read the refusals (4 min)
- [ ] Count the connections and what they cost (4 min)
- [ ] Reuse one keep-alive connection (6 min)
- [ ] Send batches of 50 inside the limit (6 min)
- [ ] Measure again, check and commit (5 min)
- [ ] ✱ Stretch: Find the batch size at which one batch call would pass the deadline of the interactive path, and say why batches stay off that path

### Session 3: Caching by input, and streaming through a gateway

#### [day3#s3] Caching by input, and streaming through a gateway

*Session 3*

- Key a response cache on the normalised input and the model and prompt versions
- Decide what may be cached and for how long
- Find and switch off the buffering that delays a stream

Course map: Day 3 of 4, session 3 of 4

#### [day3#the-same-request-twice] A third of the requests repeat, some in another case or spacing

*Repeated requests*

```
# file: two requests
Book V-07 on 2026-11-03 for 2 hours, 9 people.
book  v-07 on 2026-11-03 for 2 hours,  9 people.
```

- Lab 3.3: 120 requests need only 92 model calls
- Each model call costs money and about a second
- A cache keeps answers and serves one again when its request repeats: a hit. A request it has not seen is a miss.

#### [day3#the-key-is-the-design] The cache key, computed from each request, decides what counts as "the same request"

*Caching by input*

```
# file: cache key
key = SHA-256( normalise(text) + model version + prompt version )
```

- **Normalised text.** Repeats are found.
- **Versions.** A new model or prompt is a clean miss.
- **A hash.** Fixed length; no request text in the key store.

#### [day3#three-keys-measured] Which key gets the most hits, and at what cost?

*Measured with three keys*

| 120 requests; model changed at 60 | Calls | Hits | Old-version answers |
| --- | --- | --- | --- |
| No cache | 120 | 0 | 0 |
| Raw text | 88 | 32 | 15 |
| Normalised text | 78 | 42 | 20 |
| Normalised text and versions | 92 | 28 | 0 |

#### [day3#stale-after-a-change] Without versions in the key, a fixed model keeps serving its old mistakes

*Stale answers*

- The new version writes dates correctly
- The cache still returns the old version's day-first dates
- Emptying the cache nightly hides this until the next change

> **Also set a lifetime.** Versions handle change; expiry bounds memory.

#### [day3#what-never-to-cache] Never cache errors, or one person's data for another

*Limits of a cache*

- **Errors.** A cached 503 turns a short outage into a long one.
- **Time-bound answers.** "Tomorrow" means another date tomorrow.
- **Personal data.** Under the PDPL a cache is a copy, with the same duties.

#### [day3#a-stream-sends-pieces] A stream sends the reply in pieces: the first words arrive long before the last

*Answers in pieces*

- **60 to 80 ms** first piece, direct
- **500 to 700 ms** last of 11 pieces

> **Time to first byte**, the wait until the first piece arrives, is what a waiting person feels.

#### [day3#the-gateway-holds-it] Buffering: a gateway holds the whole answer before passing any of it on

*Through a gateway*

| Item | Value |
| --- | --- |
| Direct | about 70 ms |
| Gateway, buffering on | 500 to 900 ms |
| Gateway, buffering off | 80 to 120 ms |

> **Buffered:** the first byte arrives with the last.

#### [day3#buffering-off-per-route] Switch off buffering on the streaming route only

*The fix*

```nginx
// file: nginx.conf
location /v1/chat/completions {
    proxy_pass       http://model;
    proxy_buffering  off;
}
```

- Keep buffering on routes that never stream
- The model server can ask with `X-Accel-Buffering: no`

#### [day3#check-stale-cache] Why are the old mistakes back?

*Checkpoint*

**Question:** The booking assistant caches answers by a hash of the normalised text. On Sunday the team moves from m-2026-09 to m-2026-10, which fixes date mistakes. On Monday staff still see the old mistakes on repeated requests. What is the fix?

- A. Add the model and prompt versions to the cache key
- B. Empty the cache every night so old answers expire
- C. Key the cache on the raw text instead
- D. Stop caching answers that contain a date

#### [day3#lab-3-3] Cache the repeats, unblock the stream

Lab 3.3 · 25 min

Count model calls for 120 requests with and without a cache keyed by input and versions, then measure the first byte of a streamed reply through the gateway before and after buffering is switched off.

[Open the lab](https://sdaiaacademy.github.io/ae-204/labs/D3_3_cache_repeats_unblock.html)

- [ ] Count the model calls for 120 requests (3 min)
- [ ] Add a cache keyed by the normalised input (6 min)
- [ ] Add the versions to the key; change the model (5 min)
- [ ] Measure the first byte through the gateway (5 min)
- [ ] Switch off buffering on the stream route; check and commit (6 min)
- [ ] ✱ Stretch: Decide whether a draft for a request that names a date of tomorrow may be cached, and for how long

### Session 4: Configuration and secrets at run time

#### [day3#s4] Configuration and secrets at run time

*Session 4*

- Decide which settings are read at start and which while running
- Read secrets from a store so that a rotation needs no restart
- Keep secrets out of logs, error bodies and the repository

Course map: Day 3 of 4, session 4 of 4

#### [day3#two-changes-while-running] A timeout and a key must change while the service runs

*During an incident*

> **Recap.** To rotate a key is to replace it with a new one and revoke the old one.

- **On call.** Lowers the model timeout to 1.5 s. Lab 3.4: still 5.0 s.
- **Security engineer.** Rotates the model key. Lab 3.4: after the old key is revoked, 10 of 10 calls fail.

#### [day3#read-at-start-or-while-running] Decide for each setting when it is read

*Configuration*

| Setting | Read | Why |
| --- | --- | --- |
| Port, database path | at start | changing them live is unsafe |
| Timeouts, limits, switches | while running | levers during an incident |
| Model key | at each use | rotation without restart |
| Model version | at start | a pinned, tested change |

#### [day3#re-read-when-changed] Re-read the file when it changes, and keep the last good copy

*Settings while running*

- On each use, compare the file's modification time with the last read
- Changed: read and check it, then switch
- Broken file: keep the old settings and log why

#### [day3#a-secret-is-not-a-setting] A key in assist.json is in every copy and in the history

*Where the key lives*

- **In the config file.** Committed, cloned to every laptop, readable by all who can read the code.
- **In a secret store.** Kept outside the repository, access controlled and logged; `.secrets/` is ignored by git.

#### [day3#rotate-with-an-overlap] Rotate with an overlap: add, switch, then revoke

*Without an outage*

1. **Add** key B at the provider; A still works
2. **Switch** write B to the store; calls read B
3. **Revoke** key A, once nothing uses it

> **Lab 3.4:** key read at each use, 0 failed calls after the revoke.

#### [day3#where-keys-leak] Where else does the key turn up?

*Copies of a key*

```
# file: assist.log
model call /v1/chat/completions headers={...,
  'Authorization': 'Bearer standin-key-A'}
model answered 401 for key standin-key-A: ...
```

> **31 copies** in the log and in error bodies. Logs travel: they are shipped, kept and read by more people than any secret store.

#### [day3#redact-at-the-source] To redact is to mask a secret before it is written: do it at the source, and test for it

*Nothing secret in logs*

- Mask `Authorization` before headers are logged
- Error messages name the status, never the key
- A test or a scan searches the log for the key pattern

#### [day3#a-leaked-key-is-rotated] A key that was ever committed is rotated, not just deleted

*After a leak*

- Deleting the line leaves the key in the git history
- Clones and backups keep it too
- Rotate and revoke first; then clean the history

#### [day3#check-rotation] What happens at the revoke?

*Checkpoint*

**Question:** The booking assistant reads the model key from assist.json once, at start. The security engineer adds a new key, writes it to the secret store, and revokes the old key ten minutes later. What happens, and what is the fix?

- A. Nothing fails, since both keys work for ten minutes
- B. Calls fail until a deploy; move the key into the code
- C. Every call fails after the revoke; read the key from the store at each use
- D. Calls fail at once; rotate only during a planned restart

#### [day3#lab-3-4] Rotate the key without a restart

Lab 3.4 · 25 min

Change a timeout and rotate the model key while the service runs; count failed calls and leaked secrets, then read settings and the key at run time and redact them, and run it again.

[Open the lab](https://sdaiaacademy.github.io/ae-204/labs/D3_4_rotate_key_without.html)

- [ ] Run the rotation scenario and read the failures (4 min)
- [ ] Re-read the settings when their file changes (6 min)
- [ ] Read the key from the secret store at each use (6 min)
- [ ] Redact the key in the log and the error body (5 min)
- [ ] Measure again, check and commit (4 min)
- [ ] ✱ Stretch: Remove the key from the history of assist.json and say why the key must still be rotated

#### [day3#wrap-up] Three things to keep

*Day 3 · wrap-up*

- **Keep the work.** A durable queue, one job per key, safe repeats, a dead-letter list people read.
- **Respect the limits.** Batch, pace under the limit, reuse connections, cache by input and version.
- **Change without a restart.** Settings read while running, keys from the store, nothing secret in logs.

#### [day3#next] Day 4: Change a live service safely

*Tomorrow*

Checks against the hosted model itself, automatic checks that gate every change, a migration in small steps, and what to do first when production breaks.
