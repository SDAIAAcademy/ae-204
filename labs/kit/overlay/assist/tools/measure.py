"""Measure the booking assistant under the faults of one lab.

    uv run python tools/measure.py 2.1          # the contract cases
    uv run python tools/measure.py 2.4 --json   # the same, with one JSON line at the end

Labs: 2.1 2.2 2.3 2.4 3.1 3.2 3.3 3.4 4.3. Each run starts its own stand-in model on this
machine with the faults of the lab, so the numbers are the same on every laptop except
times, which move by a few milliseconds. No key and no network are needed.
"""

from __future__ import annotations

import json
import logging
import os
import random
import re
import sys
import tempfile
import threading
import time
from datetime import date
from io import StringIO
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from booking.assist import app, extract, settings, traffic  # noqa: E402
from booking.assist.standin import Faults, StandIn  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="assist-"))
RESULT: dict[str, Any] = {}


def start(**faults: Any) -> StandIn:
    return StandIn(Faults(**faults)).start()


def configure(url: str, **changes: Any) -> Path:
    """A copy of assist.json for this run, pointed at the stand-in."""
    data = json.loads((ROOT / "assist.json").read_text(encoding="utf-8"))
    data.update(model_url=url, **changes)
    path = TMP / "assist.json"
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    os.environ["BOOKING_ASSIST_CONFIG"] = str(path)
    if hasattr(settings, "forget"):
        settings.forget()
    return path


def table(rows: list[list[Any]], head: list[str]) -> None:
    rows = [[str(c) for c in r] for r in rows]
    width = [max(len(str(h)), *(len(r[i]) for r in rows)) if rows else len(h) for i, h in enumerate(head)]
    print("  ".join(h.ljust(w) for h, w in zip(head, width, strict=True)))
    for r in rows:
        print("  ".join(c.ljust(w) for c, w in zip(r, width, strict=True)))


def problems(d: Any) -> list[str]:
    """The measuring tool's own check of a draft, independent of schema.py."""
    if not isinstance(d, dict):
        return ["not an object"]
    out = []
    keys = ("venue_id", "date", "start_hour", "hours", "attendees", "purpose")
    if set(d) != set(keys):
        out.append("keys")
    if d.get("venue_id") not in {f"V-{n:02d}" for n in range(1, 11)}:
        out.append("venue_id")
    try:
        date.fromisoformat(str(d.get("date")))
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(d.get("date"))):
            out.append("date")
    except ValueError:
        out.append("date")
    for key, low, high in (("start_hour", 0, 23), ("hours", 1, 12), ("attendees", 1, 10**6)):
        value = d.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or not low <= value <= high:
            out.append(key)
    if d.get("purpose") not in {"meeting", "training", "sport", "event", "exhibition", "other"}:
        out.append("purpose")
    return out


def post(assist: Any, path: str, payload: Any, headers: dict[str, str] | None = None) -> tuple[int, dict[str, str], dict[str, Any]]:
    body = payload if isinstance(payload, bytes) else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    status, out_headers, answer = assist.handle("POST", path, body, headers or {})
    return status, {k.lower(): v for k, v in out_headers.items()}, answer


# ---------------------------------------------------------------- 2.1
def lab_2_1() -> None:
    s = start(latency_ms=5)
    configure(s.url, timeout_s=0.5)
    assist = app.build()
    text = traffic.requests(1)[0].text
    results = []

    def case(name: str, want: int, got: tuple[int, dict[str, str], dict[str, Any]], *more: tuple[bool, str]) -> None:
        status, headers, body = got
        why = []
        if status != want:
            why.append(f"status {status}")
        dumped = json.dumps(body, ensure_ascii=False)
        if "Traceback" in dumped or 'File "' in dumped:
            why.append("stack trace in the body")
        if status >= 400 and not (body.get("error") and body.get("request_id")):
            why.append("error body without error and request_id")
        if status >= 400 and headers.get("x-request-id") != body.get("request_id"):
            why.append("X-Request-Id header differs from the body")
        why += [reason for ok, reason in more if not ok]
        results.append([name, want, status, "ok" if not why else "FAIL: " + "; ".join(why)])

    got = post(assist, "/v1/booking-requests", {"text": text, "customer": "C-0412"})
    body, headers = got[2], got[1]
    case("a valid request", 201, got,
         (bool(body.get("request_id")) and headers.get("x-request-id") == body.get("request_id"), "no request_id in body and header"),
         (bool(body.get("model_version")) and bool(body.get("prompt_version")), "no model_version and prompt_version"))
    got = post(assist, "/v1/booking-requests", {"text": text}, {"X-Request-Id": "req-portal-0042"})
    case("the caller's request id", 201, got,
         (got[2].get("request_id") == "req-portal-0042" and got[1].get("x-request-id") == "req-portal-0042", "the caller's id is not echoed"))
    case("a body that is not JSON", 400, post(assist, "/v1/booking-requests", b'{"text": "Please book V-07'))
    case("no text", 422, post(assist, "/v1/booking-requests", {"customer": "C-0412"}))
    case("a text of 2,500 characters", 422, post(assist, "/v1/booking-requests", {"text": "x" * 2500}))
    status, h, b = assist.handle("GET", "/v1/booking-requests/99999", b"", {})
    case("a draft that does not exist", 404, (status, {k.lower(): v for k, v in h.items()}, b))
    s.set(down=True)
    got = post(assist, "/v1/booking-requests", {"text": text})
    case("the model is down", 503, got, (bool(got[1].get("retry-after")), "no Retry-After header"))
    s.set(down=False, latency_ms=2000)
    case("the model is too slow", 504, post(assist, "/v1/booking-requests", {"text": text}))
    s.stop()
    table(results, ["case", "want", "got", "result"])
    passed = sum(r[3] == "ok" for r in results)
    print(f"\n{passed} of {len(results)} contract cases pass")
    RESULT.update(passed=passed, cases=len(results), failing=[r[0] for r in results if r[3] != "ok"])


# ---------------------------------------------------------------- 2.2
def lab_2_2() -> None:
    s = start(latency_ms=1)
    configure(s.url)
    assist = app.build()
    errors = 0
    for r in traffic.requests(120, repeat_share=0):
        try:
            assist.extractor.run(r.text, r.customer, request_id=r.id)
        except Exception as error:  # noqa: BLE001 (counted and shown)
            errors += 1
            print(f"  {r.id}: {type(error).__name__}: {error}")
    rows = assist.store.drafts()
    invalid = [row for row in rows if problems(json.loads(row["draft_json"]))]
    unversioned = [row for row in rows if not (row["request_id"] and row["model_version"] and row["prompt_version"])]
    reviews = assist.store.reviews()
    calls = s.stats()["calls"]
    s.stop()
    table([["requests", 120], ["drafts written", len(rows)], ["invalid drafts written", len(invalid)],
           ["in the review queue", len(reviews)], ["rows without request id or versions", len(unversioned)],
           ["model calls", calls], ["requests that raised an error", errors]], ["measure", "value"])
    for row in invalid[:5]:
        print(f"  invalid: {problems(json.loads(row['draft_json']))} in {row['draft_json']}")
    RESULT.update(drafts=len(rows), invalid=len(invalid), review=len(reviews), unversioned=len(unversioned), calls=calls, errors=errors)


# ---------------------------------------------------------------- 2.3
def lab_2_3() -> None:
    s = start(latency_ms=150, slow_every=4, slow_ms=1500)
    configure(s.url, timeout_s=5.0)
    assist = app.build()
    deadline_s = 0.8
    requests = traffic.requests(24, repeat_share=0)
    outcome: dict[str, dict[str, Any]] = {}
    threads: list[threading.Thread] = []

    def lane(mine: list[traffic.Request]) -> None:
        for r in mine:
            box: dict[str, Any] = {}

            def call(r: traffic.Request = r, box: dict[str, Any] = box) -> None:
                box["answer"] = post(assist, "/v1/booking-requests", {"text": r.text, "customer": r.customer},
                                     {"X-Deadline-Ms": str(int(deadline_s * 1000))})
                box["at"] = time.monotonic()

            sent = time.monotonic()
            worker = threading.Thread(target=call, daemon=True)
            worker.start()
            threads.append(worker)
            worker.join(deadline_s)
            if "answer" in box and box["at"] - sent <= deadline_s:
                outcome[r.text] = {"status": box["answer"][0], "gave_up": None}
            else:
                outcome[r.text] = {"status": None, "gave_up": sent + deadline_s}

    lanes = [threading.Thread(target=lane, args=(requests[i::4],)) for i in range(4)]
    for t in lanes:
        t.start()
    for t in lanes:
        t.join()
    for t in threads:
        t.join(10)
    abandoned = {text for text, o in outcome.items() if o["status"] is None}
    not_created = {text for text, o in outcome.items() if o["status"] != 201}
    orphans = [row for row in assist.store.drafts() if row["text"] in not_created]
    after = 0.0
    for c in s.calls:
        o = outcome.get(c.text)
        if o and o["gave_up"] and c.ended > o["gave_up"]:
            after += c.ended - max(o["gave_up"], c.started)
    statuses: dict[str, int] = {}
    for o in outcome.values():
        key = "no answer in time" if o["status"] is None else str(o["status"])
        statuses[key] = statuses.get(key, 0) + 1
    stopped = s.stats()["stopped_by_deadline"]
    s.stop()
    table([["requests (deadline 800 ms each)", len(requests)], *[[f"caller got: {k}", v] for k, v in sorted(statuses.items())],
           ["drafts written that no caller received", len(orphans)], ["model time after the caller gave up (ms)", round(after * 1000)],
           ["model calls stopped at the deadline", stopped]], ["measure", "value"])
    RESULT.update(abandoned=len(abandoned), orphans=len(orphans), after_ms=round(after * 1000), statuses=statuses, stopped=stopped)


# ---------------------------------------------------------------- 2.4
def lab_2_4() -> None:
    from booking.assist import retry
    from booking.assist.client import ModelClient

    s = start(latency_ms=0)
    client = ModelClient(s.url, timeout_s=2.0)
    rng = random.Random(7)
    waited: list[float] = []

    def run(texts: list[str]) -> tuple[int, int]:
        budget = retry.RetryBudget(retry.BUDGET_RATIO) if retry.BUDGET_RATIO is not None else None
        ok = 0
        for text in texts:
            def model(text: str = text) -> Any:
                return retry.call(lambda: client.chat(extract.messages_for(text)), retry.POLICIES["client"],
                                  sleep=waited.append, rng=rng, budget=budget)

            def assist_layer(model: Any = model) -> Any:
                return retry.call(model, retry.POLICIES["assist"], sleep=waited.append, rng=rng)

            try:
                retry.call(assist_layer, retry.POLICIES["portal"], sleep=waited.append, rng=rng)
                ok += 1
            except Exception:  # noqa: BLE001 (a failed request is what is counted)
                pass
        return ok, s.stats()["calls"]

    texts = [r.text for r in traffic.requests(200, repeat_share=0)]
    s.set(down=True)
    s.reset()
    _, outage_calls = run(texts[:20])
    s.set(down=False)
    s.reset()
    _, rejected_calls = run([""] * 10)
    s.set(fail_every=10)
    s.reset()
    partial_ok, partial_calls = run(texts)
    s.stop()
    client_policy = retry.POLICIES["client"]
    sends: list[float] = []
    for _ in range(100):
        t = 0.0
        for attempt in range(2, client_policy.attempts + 1):
            t += client_policy.delay(attempt, rng)
            sends.append(t)
    buckets: dict[int, int] = {}
    for t in sends:
        buckets[int(t * 100)] = buckets.get(int(t * 100), 0) + 1
    burst = max(buckets.values()) if buckets else 0
    attempts = [retry.POLICIES[layer].attempts for layer in ("portal", "assist", "client")]
    table([["attempts per layer (portal, assist, client)", attempts],
           ["outage: model calls for 20 requests", outage_calls],
           ["outage: calls per request", round(outage_calls / 20, 1)],
           ["rejected (400): model calls for 10 requests", rejected_calls],
           ["1 call in 10 fails: requests that succeed, of 200", partial_ok],
           ["1 call in 10 fails: model calls", partial_calls],
           ["100 callers fail at once: most retries in one 10 ms", burst]], ["measure", "value"])
    RESULT.update(outage_calls=outage_calls, rejected_calls=rejected_calls, partial_ok=partial_ok, partial_calls=partial_calls, burst=burst, attempts=attempts)


# ---------------------------------------------------------------- 3.1
def lab_3_1() -> None:
    from booking.assist import jobs

    s = start(latency_ms=1)
    configure(s.url)
    db = str(TMP / "jobs.sqlite")
    assist = app.build(jobs_db=db)
    worker = jobs.Worker(assist.queue, assist.extractor)
    first = traffic.requests(30, repeat_share=0)
    # 1. the model is up; the portal sends 5 requests and, after a timeout, sends 3 of them again
    for r in first[:5] + first[:3]:
        post(assist, "/v1/jobs", {"text": r.text, "customer": r.customer}, {"Idempotency-Key": r.id})
    for now in (0.0, 1.0):
        worker.run_once(now)
    drafts = assist.store.drafts()
    duplicates = len(drafts) - len({d["text"] for d in drafts})
    # 2. the model goes down; 25 requests and one blank one arrive; the worker restarts halfway
    s.set(down=True)
    accepted, ids = 0, []
    for r in [*first[5:], traffic.Request("R-9999", "C-0999", "en", "   ")]:
        status, _, body = post(assist, "/v1/jobs", {"text": r.text, "customer": r.customer}, {"Idempotency-Key": r.id})
        accepted += status == 202
        ids.append(body.get("job_id"))
    for now in (10.0, 15.0, 20.0, 30.0):
        worker.run_once(now)
    queue = jobs.make_queue(db)  # the process restarts: only what was stored survives
    assist.queue = queue
    worker = jobs.Worker(queue, assist.extractor)
    s.set(down=False)
    for now in range(50, 200, 10):
        worker.run_once(float(now))
    texts = {d["text"] for d in assist.store.drafts()}
    completed = sum(r.text in texts for r in first[5:])
    dead = sum(1 for i in ids if i and (queue.get(i) or {}).get("status") == "dead")
    s.stop()
    table([["portal sends 8 (3 are resends)", 8], ["drafts written", len(drafts)], ["duplicate drafts", duplicates],
           ["outage: requests answered 202", accepted], ["completed after the model came back, of 25", completed],
           ["lost", 25 - completed], ["dead-letter jobs", dead]], ["measure", "value"])
    RESULT.update(duplicates=duplicates, accepted=accepted, completed=completed, lost=25 - completed, dead=dead)


# ---------------------------------------------------------------- 3.2
def lab_3_2() -> None:
    from booking.assist import recheck

    s = start(latency_ms=10, rate_per_s=20, handshake_ms=30, per_item_ms=2)
    texts = [r.text for r in traffic.requests(100, repeat_share=0)]
    client = recheck.make_client(s.url)
    began = time.monotonic()
    answers = recheck.recheck(client, texts)
    seconds = time.monotonic() - began
    stats = s.stats()
    s.stop()
    failed = sum(a is None for a in answers)
    refused = stats["statuses"].get(429, 0)
    table([["texts to re-check", len(texts)], ["requests sent", stats["calls"]], ["refused (429)", refused],
           ["texts without an answer", failed], ["connections opened", stats["connections"]],
           ["time spent opening connections (s)", round(stats["connections"] * 0.030, 2)], ["seconds", round(seconds, 2)]], ["measure", "value"])
    RESULT.update(calls=stats["calls"], refused=refused, failed=failed, connections=stats["connections"], seconds=round(seconds, 2))


# ---------------------------------------------------------------- 3.3
def first_byte(url: str, path: str, text: str) -> tuple[float, float, str]:
    import http.client
    from urllib.parse import urlsplit

    parts = urlsplit(url)
    conn = http.client.HTTPConnection(parts.hostname or "127.0.0.1", parts.port, timeout=10)
    body = json.dumps({"model": "m-2026-09", "stream": True, "messages": extract.messages_for(text)}).encode("utf-8")
    began = time.monotonic()
    conn.request("POST", path, body, {"Content-Type": "application/json"})
    response = conn.getresponse()
    first = response.read1(1)
    at_first = time.monotonic() - began
    rest = response.read()
    total = time.monotonic() - began
    conn.close()
    return at_first, total, (first + rest).decode("utf-8", "replace")


def lab_3_3() -> None:
    from booking.assist import gateway

    s = start(latency_ms=1)
    configure(s.url, model="m-2026-09")
    assist = app.build()
    extractor = assist.extractor
    hits, stale = 0, 0
    original = extractor.cache.get

    def counted(key: str) -> Any:
        nonlocal hits, stale
        value = original(key)
        if value is not None:
            hits += 1
            stale += value.get("model") != extractor.client.model
        return value

    extractor.cache.get = counted  # type: ignore[method-assign]
    requests = traffic.requests(120)
    for i, r in enumerate(requests):
        if i == 60:
            extractor.client.model = "m-2026-10"  # the team moves to the next model version
        extractor.run(r.text, r.customer, request_id=r.id)
    calls = s.stats()["calls"]
    distinct = len({traffic.normalise(r.text) for r in requests[:60]}) + len({traffic.normalise(r.text) for r in requests[60:]})
    main_hits, main_stale = hits, stale
    # the team changes the prompt: an answer cached under the old prompt must not be served
    original_prompt, stale_prompt, seen = extract.PROMPT_VERSION, 0, set()
    extract.PROMPT_VERSION = "p-4"
    for r in requests[60:70]:
        before = hits
        extractor.run(r.text, r.customer, request_id=r.id)
        stale_prompt += hits > before and traffic.normalise(r.text) not in seen
        seen.add(traffic.normalise(r.text))
    extract.PROMPT_VERSION = original_prompt
    hits, stale = main_hits, main_stale
    s.stop()
    s = start(latency_ms=20, chunk_ms=40)
    g = gateway.Gateway(s.url).start()
    text = requests[0].text
    direct_first, direct_total, _ = first_byte(s.url, "/v1/chat/completions", text)
    via_first, via_total, streamed = first_byte(g.url, "/v1/chat/completions", text)
    g.stop()
    s.stop()
    table([["requests", 120], ["model calls", calls], ["answers served from the cache", hits],
           ["of which from the old model version", stale], ["calls if every repeat were found", distinct],
           ["after a prompt change: answers of the old prompt served, of 10", stale_prompt],
           ["stream, direct: first byte (ms)", round(direct_first * 1000)], ["stream, direct: last byte (ms)", round(direct_total * 1000)],
           ["stream, through the gateway: first byte (ms)", round(via_first * 1000)], ["stream, through the gateway: last byte (ms)", round(via_total * 1000)]],
          ["measure", "value"])
    RESULT.update(calls=calls, hits=hits, stale=stale, stale_prompt=stale_prompt, distinct=distinct, direct_first_ms=round(direct_first * 1000),
                  via_first_ms=round(via_first * 1000), via_total_ms=round(via_total * 1000), streamed_ok="[DONE]" in streamed)


# ---------------------------------------------------------------- 3.4
def lab_3_4() -> None:
    s = start(latency_ms=5, keys=["standin-key-A"])
    store = TMP / "secrets"
    store.mkdir()
    (store / "model_key").write_text("standin-key-A\n", encoding="utf-8")
    os.environ["BOOKING_SECRETS_DIR"] = str(store)
    config = configure(s.url, timeout_s=5.0)
    if "model_key" in json.loads(config.read_text(encoding="utf-8")):
        data = json.loads(config.read_text(encoding="utf-8"))
        data["model_key"] = "standin-key-A"
        config.write_text(json.dumps(data, indent=2), encoding="utf-8")
    logs = StringIO()
    handler = logging.StreamHandler(logs)
    logger = logging.getLogger("booking")
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    assist = app.build()
    bodies: list[str] = []
    texts = [r.text for r in traffic.requests(30, repeat_share=0)]

    def send(batch: list[str]) -> int:
        failed = 0
        for text in batch:
            status, _, body = post(assist, "/v1/booking-requests", {"text": text})
            bodies.append(json.dumps(body, ensure_ascii=False))
            failed += status != 201
        return failed

    before = send(texts[:5])
    data = json.loads(config.read_text(encoding="utf-8"))
    data["timeout_s"] = 1.5  # the on-call engineer lowers the timeout while the service runs
    config.write_text(json.dumps(data, indent=2), encoding="utf-8")
    later = time.time() + 2
    os.utime(config, (later, later))
    send(texts[5:6])
    timeout_now = assist.settings().timeout_s
    (store / "model_key").write_text("standin-key-B\n", encoding="utf-8")  # the key is rotated in the store
    s.set(keys=["standin-key-A", "standin-key-B"])
    overlap = send(texts[6:11])
    s.set(keys=["standin-key-B"])  # the old key is revoked
    after = send(texts[11:21])
    s.stop()
    logger.removeHandler(handler)
    leaks = sum(text.count("standin-key-") for text in [logs.getvalue(), *bodies])
    repo_config = json.loads((ROOT / "assist.json").read_text(encoding="utf-8"))
    table([["failed calls before any change, of 5", before], ["timeout after the file changed (s), wanted 1.5", timeout_now],
           ["failed calls while both keys work, of 5", overlap], ["failed calls after the old key is revoked, of 10", after],
           ["copies of a key in the log and the error bodies", leaks], ["assist.json holds a key", "model_key" in repo_config]], ["measure", "value"])
    RESULT.update(before=before, timeout_now=timeout_now, overlap=overlap, after=after, leaks=leaks, key_in_config="model_key" in repo_config)


# ---------------------------------------------------------------- 4.3
def lab_4_3() -> None:
    from booking.assist import facade

    s = start(latency_ms=1)
    configure(s.url)
    assist = app.build()
    front = facade.Facade(assist.extractor, assist.store)
    served: dict[str, int] = {}
    for r in traffic.requests(120, repeat_share=0):
        out = front.handle(r.text, r.customer)
        key = f"{facade.language(r.text)} -> {out['served']}"
        served[key] = served.get(key, 0) + 1
    rows = [dict(r) for r in assist.store.execute("SELECT * FROM comparisons ORDER BY id")]
    s.stop()
    table([[k, v] for k, v in sorted(served.items())], ["language -> path", "requests"])
    print(f"\ncomparisons kept: {len(rows)}")
    fields = ("venue_id", "date", "start_hour", "hours", "attendees", "purpose")
    agreement: dict[str, dict[str, float]] = {}
    if rows:
        out = []
        for lang in ("en", "ar"):
            mine = [r for r in rows if r["lang"] == lang]
            if not mine:
                continue
            pairs = [(json.loads(r["legacy_json"]), json.loads(r["new_json"])) for r in mine]
            line = {f: sum(a.get(f) == b.get(f) for a, b in pairs) / len(pairs) for f in fields}
            line["all six"] = sum(all(a.get(f) == b.get(f) for f in fields) for a, b in pairs) / len(pairs)
            agreement[lang] = line
            out.append([lang, len(mine), *[f"{100 * line[f]:.0f}%" for f in (*fields, "all six")]])
        print()
        table(out, ["lang", "n", *fields, "all six"])
        want = sys.argv[sys.argv.index("--disagreements") + 1] if "--disagreements" in sys.argv else None
        if want:
            print(f"\ndisagreements ({want}), first 8:")
            shown = 0
            for r in [r for r in rows if r["lang"] == want]:
                a, b = json.loads(r["legacy_json"]), json.loads(r["new_json"])
                diff = [f for f in fields if a.get(f) != b.get(f)]
                if diff and shown < 8:
                    shown += 1
                    print(f"- {r['text']}\n    legacy: {[a.get(f) for f in diff]}  new: {[b.get(f) for f in diff]}  ({', '.join(diff)})")
    RESULT.update(comparisons=len(rows), served=served, routing=dict(facade.ROUTING), agreement=agreement,
                  complete=sum(bool(r.get("legacy_json")) and bool(r.get("new_json")) for r in rows))


LABS = {"2.1": lab_2_1, "2.2": lab_2_2, "2.3": lab_2_3, "2.4": lab_2_4, "3.1": lab_3_1, "3.2": lab_3_2, "3.3": lab_3_3, "3.4": lab_3_4, "4.3": lab_4_3}

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    names = [a for a in sys.argv[1:] if a in LABS]
    if not names:
        print(__doc__)
        raise SystemExit(2)
    print(f"lab {names[0]}\n")
    LABS[names[0]]()
    if "--json" in sys.argv:
        print("RESULT " + json.dumps(RESULT, ensure_ascii=False))
