---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.5.0"
lab: "3.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D3_3_cache_repeats_unblock.html"
---

# Lab 3.3 · Cache the repeats, unblock the stream

Count model calls for 120 requests with and without a cache keyed by input and versions, then measure the first byte of a streamed reply through the gateway before and after buffering is switched off.

Day 3 · Session 3: Caching by input, and streaming through a gateway

### Goal

A third of the booking requests repeat an earlier one, some in another case or spacing, and every repeat is paid for again. Cache the model's answers by the normalised input and the model and prompt versions, so that no answer of an old model is served after a change. Then find why a streamed reply arrives all at once through the gateway, and fix it on that route only.

## What you need

- The workspace; the lab starts from `start/3.3`: the booking service with the booking assistant, the cache module `src/booking/assist/cache.py` (`NoCache`, `DictCache`, `key_for`, `make_cache`) and the gateway `src/booking/assist/gateway.py` with its table `ROUTES`
- The measurement sends 120 requests and moves the model from m-2026-09 to m-2026-10 after the 60th; then it streams one reply of 11 pieces, 40 ms apart, directly and through the gateway
- AI policy: full. Use Sanad or your own coding agent if you like; you own and explain every line

### Count the model calls for 120 requests 3 min

```bash
# file: terminal
uv run ../lab.py start 3.3
uv run python tools/measure.py 3.3
```

120 model calls, no answer from the cache, and 92 calls if every repeat were found. Read `Extractor.run` in `extract.py`: where does it ask the cache, and with which three values does it build the key?

### Add a cache keyed by the normalised input 6 min

Make `make_cache` return a `DictCache`, and make `key_for` return the normalised text: `normalise` in `traffic.py` folds case and spaces. Measure again.

You should see about 78 calls and 42 answers from the cache, which is more than the 28 that 92 calls allow. Read the next line: about 20 answers came from the old model version, after the switch. Those are answers with the date mistakes the new version fixed.

### Add the versions to the key; change the model 5 min

Build the key from the normalised text, the model version and the prompt version, joined with a separator, and return its SHA-256 hex digest (`hashlib`), so that the key has a fixed length and holds no request text. The measurement changes the model halfway, and at the end changes the prompt and sends ten requests again, for you.

```bash
# file: terminal
uv run python tools/measure.py 3.3
```

Expect 92 calls, 28 answers from the cache, and 0 from the old version.

### Measure the first byte through the gateway 5 min

Read the last four lines of the table. Directly, the first piece of the stream arrives after about 60 to 80 ms (a first run can take longer while the stand-in warms up) and the last after about 500 to 700 ms. Through the gateway, the first byte comes with the last one, somewhere between 500 and 900 ms. Read the handler in `gateway.py`: what does it do with the answer when the route says `"buffer": True`?

### Switch off buffering on the stream route; check and commit 6 min

In `ROUTES`, switch off buffering for `/v1/chat/completions`, which streams. Leave `/v1/batch` as it is: its answers never stream.

```bash
# file: terminal
uv run python tools/measure.py 3.3
uv run pytest
git add -A
git commit -m "Booking assistant: cache by normalised text and versions; no buffering on the stream route"
uv run ../lab.py check 3.3
```

The first byte through the gateway should now arrive in about 80 to 120 ms, and the stream should still arrive whole.

### ✱ Stretch

A request reads "book V-03 tomorrow for 3 hours". Decide whether its draft may be cached, under which key and for how long, and write your rule as a comment above `key_for`.

## Check yourself

1. The key on normalised text alone found more repeats than the key with versions. Which number is right, and why is 92 the lowest possible number of calls?
2. Name two kinds of answer that your cache must never return.
3. Why keep buffering on `/v1/batch` at all?
