---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.8.0"
lab: "3.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D3_2_nightly_recheck_requests.html"
---

# Lab 3.2 · The nightly re-check of 100 requests

Re-check 100 stored requests one call at a time, then over one reused connection and through the batch endpoint, and compare refusals, connections and time.

Day 3 · Session 2: Batch endpoints, rate limits and connection pools

### Goal

Each night the booking assistant asks the model again about the stored requests. The provider allows 20 requests per second on a key the daytime service shares, and offers a batch endpoint of up to 50 texts per request. Make the re-check finish with no refusal, over as few connections as possible, and measure refusals, connections and time before and after.

## What you need

- The workspace; the lab starts from `start/3.2`: the booking service with the booking assistant and the re-check in `src/booking/assist/recheck.py`
- The model client in `src/booking/assist/client.py`: `ModelClient` has a `keep_alive` switch and a `batch(texts)` method
- The stand-in's limits in this lab: 20 requests per second, 30 ms to open a connection, 10 ms per call, 2 ms per text in a batch
- AI policy: full. Use Sanad or your own coding agent if you like; you own and explain every line

### Run the re-check and read the refusals 4 min

```bash
# file: terminal
uv run ../lab.py start 3.2
uv run python tools/measure.py 3.2
```

100 texts, 100 requests, and some refused with 429. Your count depends on the speed of your laptop: between 19 and 40 is usual. Each refusal is a text without an answer in the morning. Read `recheck` and `one`: how many threads, how many calls per text, and what happens to a text whose call fails? Work out the rate the job sent at, from the requests and the seconds, and compare it with the limit.

### Count the connections and what they cost 4 min

The table says 100 connections, and 30 ms to open each. Work out the share of the run spent opening connections. Then read `ModelClient.connection` and the end of `ModelClient.post`: when is a connection closed?

### Reuse one keep-alive connection 6 min

In `make_client`, build the client with `keep_alive=True`. Each thread now keeps its own connection open between calls. Measure again.

```bash
# file: terminal
uv run python tools/measure.py 3.2
```

The connections drop to 8, and the refusals rise, to about 80. Explain why before you go on: what did faster calls do to the number of requests in each second?

### Send batches of 50 inside the limit 6 min

Rewrite `recheck` so that it:

- splits the texts into batches of at most 50 and sends them one after the other, from one thread, with `client.batch`; the answer's `"outputs"` holds one string per text, in order
- sends no more than 10 requests per second: half the provider's limit, because the daytime service uses the same key
- gives `None` to every text of a batch whose call fails, so that the list still has one answer per text, in order

### Measure again, check and commit 5 min

```bash
# file: terminal
uv run python tools/measure.py 3.2
uv run pytest
git add -A
git commit -m "Re-check: batches of 50, paced under the limit, one kept-alive connection"
uv run ../lab.py check 3.2
```

Expect 2 requests, 1 connection, 0 refused, 0 texts without an answer, and well under a second.

### ✱ Stretch

On the stand-in, one batch call takes about 10 ms plus 2 ms per text. Find the batch size at which one batch call would pass the 800 ms deadline of the interactive path (lab 2.3), and say in two sentences why batches stay off that path even when they are small.

## Check yourself

1. Why did keep-alive alone raise the refusals, when it made every call faster?
2. Tonight there are 3,000 texts. How many batch requests is that, and how many seconds at 10 requests per second?
3. When would you send single calls even though a batch endpoint exists?
