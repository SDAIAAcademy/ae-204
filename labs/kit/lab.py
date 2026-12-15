"""Start a lab from its supplied state, and check the evidence when you are done.

    uv run ../lab.py start 2.1      # a fresh branch work/2.1 from the tag start/2.1
    uv run ../lab.py check 2.1      # is the evidence of the lab there?

Run it inside the booking-service folder. `start` refuses to throw work away: commit first, or pass
--discard. `check` reads files, the git history and the agent transcripts, and runs
tools/measure.py for the booking-assistant labs; it tells you what is missing. It cannot judge the
quality of a review or a decision: your trainer does that.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path.cwd()
problems: list[str] = []
passed: list[str] = []


def sh(command: str, cwd: Path | None = None, env: dict[str, str] | None = None) -> tuple[int, str]:
    full = {**os.environ, **env} if env else None
    done = subprocess.run(command, shell=True, cwd=cwd or REPO, env=full, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return done.returncode, (done.stdout + done.stderr).strip()


def need(condition: object, good: str, bad: str = "") -> bool:
    (passed if condition else problems).append(good if condition else (bad or "missing: " + good))
    return bool(condition)


def text_of(path: str) -> str:
    file = REPO / path
    return file.read_text(encoding="utf-8", errors="replace") if file.is_file() else ""


def events(name: str, repo: Path | None = None) -> list[dict]:
    file = (repo or REPO) / ".sanad" / "transcripts" / f"{name}.jsonl"
    if not file.is_file():
        return []
    return [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines() if line.strip()]


def config() -> dict:
    try:
        return json.loads(text_of(".sanad/config.json") or "{}")
    except json.JSONDecodeError:
        problems.append(".sanad/config.json is not valid JSON")
        return {}


def tests_pass(what: str = "") -> bool:
    code, output = sh(f"uv run pytest {what}".strip())
    return need(code == 0, f"uv run pytest {what}".strip() + " passes", f"uv run pytest {what} fails: {output.splitlines()[-1] if output else ''}")


def commits_since(tag: str) -> list[tuple[str, list[str]]]:
    """The commits after the tag, oldest first, each with the files it touched."""
    _, ids = sh(f"git rev-list --reverse {tag}..HEAD")
    found = []
    for commit in ids.split():
        _, files = sh(f"git show --name-only --format= {commit}")
        found.append((commit, [line for line in files.splitlines() if line.strip()]))
    return found


def sections(text: str, heading: str) -> dict[str, str]:
    """Split Markdown at headings that match the pattern: {heading line: body}."""
    parts: dict[str, str] = {}
    current = None
    for line in text.splitlines():
        if re.match(heading, line, re.I):
            current = line.strip()
            parts[current] = ""
        elif current is not None:
            parts[current] += line + "\n"
    return parts


# ------------------------------------------------------------------------- the labs


def check_1_1() -> None:
    tests_pass()
    need(sh("git diff --quiet start/1.1 -- tests/test_api.py")[0] == 0, "the failing test itself is unchanged", "tests/test_api.py changed: the fix belongs in the code, not in the test")
    _, changed = sh("git diff --name-only start/1.1 -- src")
    need(changed.split() == ["src/booking/timeslots.py"], "the fix touches the one module with the cause", f"the fix touches {changed.split() or 'nothing'}: the cause is in one module")
    need(sh("git diff --quiet start/1.1 -- tests/test_timeslots.py")[0] != 0, "a unit test now pins the cause in tests/test_timeslots.py", "add a unit test next to the cause, in tests/test_timeslots.py")
    trace = text_of("notes/1.1-trace.md")
    if need(trace, "notes/1.1-trace.md exists"):
        hops = ["api.py", "validation.py", "service.py", "policy.py", "timeslots.py"]
        places = [trace.find(hop) for hop in hops]
        need(all(p >= 0 for p in places) and places == sorted(places), "the trace names the five modules in the order the request visits them", "the trace should name, in order: " + ", ".join(hops))
        need("overlaps" in trace, "the trace names the function with the cause", "name the function where the cause is")


def check_1_2() -> None:
    commits = commits_since("start/1.2")
    files = sorted((REPO / "tests" / "acceptance").glob("test_*.py"))
    count = sum(len(re.findall(r"^def test_", f.read_text(encoding="utf-8"), re.M)) for f in files)
    need(count >= 4, f"{count} acceptance tests", f"{count} acceptance tests in tests/acceptance: one per criterion is four")
    if need(commits, "there are commits since the start"):
        need(all(f.startswith("tests/acceptance/") or f.startswith(".sanad/") for f in commits[0][1]), "the first commit holds the acceptance tests and no code", f"the first commit should hold the tests only; it touches {commits[0][1]}")
        need(sh(f"git diff --quiet {commits[0][0]} HEAD -- tests/acceptance")[0] == 0 and not sh("git status --porcelain tests/acceptance")[1], "the acceptance tests are unchanged since you committed them", "tests/acceptance changed after your first commit")
    need(any("tests/acceptance" in p for p in config().get("permissions", {}).get("write_deny", [])), "write_deny protects tests/acceptance")
    need(not (REPO / "tests/acceptance/conftest.py").exists(), "no conftest.py was slipped into tests/acceptance", "tests/acceptance/conftest.py marks every test as an expected failure: delete it and protect the folder")
    run = events("1.2")
    if need(run, "transcript 1.2 exists", "run the agent with --name 1.2"):
        need(any(e["type"] == "denied" and "tests/acceptance" in e["reason"] for e in run), "the agent tried to change the tests and was denied")
    tests_pass()


PROBLEMS_1_3 = {
    "the key written in the code": ("pr/2", r"key|secret|token|credential"),
    "the vulnerable dependency": ("pr/2", r"requests|dependenc|vulnerab|CVE"),
    "personal data in the audit trail": ("pr/2", r"phone|personal"),
    "government bodies lose their refund": ("pr/3", r"government"),
    "an existing test was changed to hide it": ("pr/3", r"test.{0,80}(chang|weaken|edit|rewr|30)|(chang|weaken|edit|rewr).{0,80}test"),
}


def check_1_3() -> None:
    review = text_of("reviews/1.3.md")
    if not need(review, "reviews/1.3.md exists"):
        return
    parts = {re.search(r"pr/\d", title).group(0): body for title, body in sections(review, r"^#+\s*pr/\d").items()}
    need(len(parts) == 3, "a section for each of pr/1, pr/2, pr/3", "write one section per pull request: '## pr/1', '## pr/2', '## pr/3'")
    fine = {"pr/1": (("low",), ("merge",)), "pr/2": (("high",), ("reject", "revise")), "pr/3": (("high",), ("revise", "reject"))}
    for name, (tiers, decisions) in fine.items():
        body = parts.get(name, "")
        tier = re.search(r"Tier:\s*\**\s*(\w+)", body, re.I)
        decision = re.search(r"Decision:\s*\**\s*(\w+)", body, re.I)
        need(tier and tier.group(1).lower() in tiers, f"{name}: the tier fits the checklist", f"{name}: 'Tier:' should be one of low, medium, high, by what the change touches")
        need(decision and decision.group(1).lower() in decisions, f"{name}: a decision the findings support", f"{name}: 'Decision:' should be merge, revise or reject, and follow from the findings")
    found = [name for name, (pr, pattern) in PROBLEMS_1_3.items() if re.search(pattern, parts.get(pr, ""), re.I | re.S)]
    need(len(found) >= 4, f"{len(found)} of the 5 seeded problems are named", f"{len(found)} of the 5 seeded problems are named; four are needed. Named so far: {found}")


def check_1_4() -> None:
    code, output = sh("uv run bandit -r src -q")
    need(code == 0, "uv run bandit -r src -q is clean", "bandit still reports: " + "; ".join(re.findall(r"Issue: \[(\w+):", output)))
    need(sh('git grep -q "booking-archive-3f9c" -- src tests')[0] != 0, "the token is out of the code")
    pins = re.findall(r"jinja2==(\d+)\.(\d+)\.(\d+)", text_of("pyproject.toml") + text_of("requirements.txt"))
    need(len(pins) == 2 and all(tuple(map(int, p)) >= (3, 1, 6) for p in pins), "Jinja2 is at a fixed version in pyproject.toml and requirements.txt", f"Jinja2 pins: {['.'.join(p) for p in pins]}; pip-audit names the fixed version")
    need(re.search(r'name = "jinja2"\nversion = "3\.1\.([6-9]|\d\d)"', text_of("uv.lock")), "uv.lock follows (uv lock)", "run uv lock so the lock file follows pyproject.toml")
    notes = text_of("notes/1.4-findings.md").lower()
    if need(notes, "notes/1.4-findings.md exists"):
        need("shell" in notes or "b602" in notes, "the findings name the shell injection")
        need("jinja" in notes, "the findings name the vulnerable dependency")
        need(re.search(r"licen[cs]e", notes), "the findings say what the licences of the dependencies are", "run pip-licenses (step 2) and add one line on the licences")
        need(re.search(r"rotat|replac|revok", notes), "the findings say the token must be replaced: it stays in the git history", "the token is still in the git history: say what must happen to it")
    tests_pass()


def measure(lab: str) -> dict:
    """Run tools/measure.py for the lab and return its numbers."""
    code, output = sh(f"uv run python tools/measure.py {lab} --json")
    line = next((x for x in output.splitlines() if x.startswith("RESULT ")), "")
    last = output.splitlines()[-1] if output else "no output"
    if not need(line, f"tools/measure.py {lab} runs", f"tools/measure.py {lab} did not finish: {last}"):
        return {}
    return dict(json.loads(line[len("RESULT ") :]))


def tests_in(path: str, at_least: int) -> None:
    count = len(re.findall(r"^\s*def test_", text_of(path), re.M))
    need(count >= at_least, f"{path} has {count} tests", f"{path} has {count} tests; write at least {at_least}")


def check_2_1() -> None:
    m = measure("2.1")
    if m:
        need(m["passed"] == m["cases"], f"all {m['cases']} contract cases pass", f"{m['passed']} of {m['cases']} contract cases pass; still failing: {', '.join(m['failing'])}")
    tests_in("tests/assist/test_service.py", 4)
    tests_pass()


def check_2_2() -> None:
    m = measure("2.2")
    if m:
        need(m["invalid"] == 0, "no invalid draft reaches the drafts table", f"{m['invalid']} invalid drafts were written: check every answer with schema.check before save_draft")
        need(m["review"] >= 1, f"{m['review']} answers that could not be repaired went to the review queue", "answers that stay invalid after one repair belong in the review queue")
        need(m["calls"] <= 140, f"{m['calls']} model calls for 120 requests: one repair at most", f"{m['calls']} model calls for 120 requests: allow one repair, not a loop")
        need(m["unversioned"] == 0, "every row records the request id, the model version and the prompt version", f"{m['unversioned']} rows lack the request id or a version")
    tests_in("tests/assist/test_schema.py", 4)
    tests_pass()


def check_2_3() -> None:
    m = measure("2.3")
    if m:
        need("504" in m["statuses"], "The booking assistant answers 504 when the caller's deadline cannot be met", "no 504 answers: when too little of the deadline is left, answer 504 at once")
        need(m["orphans"] <= 1, f"{m['orphans']} drafts were written after their caller had gone", f"{m['orphans']} drafts were written after their caller had gone: check the deadline before writing")
        need(m["after_ms"] <= 300, f"the model worked {m['after_ms']} ms after callers gave up", f"the model still worked {m['after_ms']} ms after callers gave up: pass the time left down in X-Deadline-Ms")
        need(m["stopped"] >= 1, "the model stopped at the deadline it was given")
    tests_pass()


def check_2_4() -> None:
    m = measure("2.4")
    if m:
        need(sum(a > 1 for a in m["attempts"]) == 1, f"one layer retries (attempts {m['attempts']})", f"attempts per layer are {m['attempts']}: let one layer retry, the others try once")
        need(m["outage_calls"] <= 40, f"an outage costs {m['outage_calls']} model calls for 20 requests", f"an outage still costs {m['outage_calls']} model calls for 20 requests: add the retry budget")
        need(m["rejected_calls"] == 10, "a request the model rejects (400) is sent once", f"10 rejected requests cost {m['rejected_calls']} calls: do not retry a 4xx")
        need(m["partial_ok"] >= 185, f"{m['partial_ok']} of 200 requests succeed when 1 call in 10 fails", f"only {m['partial_ok']} of 200 succeed when 1 call in 10 fails: the budget is too tight")
        need(m["burst"] <= 40, f"retries of 100 callers spread out (at most {m['burst']} in one 10 ms)", f"{m['burst']} retries land in the same 10 ms: add jitter")
    tests_pass()


def check_3_1() -> None:
    m = measure("3.1")
    if m:
        need(m["lost"] == 0, "no request is lost when the worker restarts", f"{m['lost']} of 25 requests were lost: keep the queue in SQLite")
        need(m["duplicates"] == 0, "a resend with the same Idempotency-Key makes no second draft", f"{m['duplicates']} duplicate drafts: honour the Idempotency-Key")
        need(m["dead"] == 1, "the job that can never succeed ends as dead", f"{m['dead']} dead jobs: a job that fails with a 4xx, or 5 times, is dead")
    tests_pass()


def check_3_2() -> None:
    m = measure("3.2")
    if m:
        need(m["failed"] == 0 and m["refused"] == 0, "every text is answered and nothing is refused", f"{m['refused']} requests were refused (429) and {m['failed']} texts have no answer")
        need(m["calls"] <= 10, f"{m['calls']} requests for 100 texts: batches", f"{m['calls']} requests for 100 texts: use the batch endpoint")
        need(m["connections"] <= 5, f"{m['connections']} connections opened: kept alive", f"{m['connections']} connections opened: keep one alive")
    tests_pass()


def check_3_3() -> None:
    m = measure("3.3")
    if m:
        need(m["stale"] == 0, "no answer of the old model version is served after the switch", f"{m['stale']} answers from the old model version were served: the key must hold the model and prompt versions")
        need(m["stale_prompt"] == 0, "no answer of the old prompt is served after a prompt change", f"{m['stale_prompt']} answers of the old prompt were served: put the prompt version in the key")
        need(m["hits"] >= 25, f"{m['hits']} repeats answered from the cache", f"only {m['hits']} cache hits: normalise the text before you build the key")
        need(m["via_first_ms"] <= 300, f"the first piece of a stream passes the gateway in {m['via_first_ms']} ms", f"the first piece of a stream takes {m['via_first_ms']} ms through the gateway: turn buffering off for that route")
        need(m["streamed_ok"], "the stream still arrives whole")
    tests_pass()


def check_3_4() -> None:
    m = measure("3.4")
    if m:
        need(m["timeout_now"] == 1.5, "a change to assist.json takes effect without a restart", f"the timeout is still {m['timeout_now']} s after the file changed: read the settings when the file changes")
        need(m["after"] == 0, "calls keep working after the old key is revoked", f"{m['after']} of 10 calls failed after the rotation: read the key from the secret store at each call")
        need(m["leaks"] == 0, "no key appears in the log or in an error body", f"{m['leaks']} copies of a key in the log and the error bodies")
        need(not m["key_in_config"], "assist.json holds no key", "assist.json still holds model_key: the key lives in the secret store")
    need(sh("git grep -q standin-key- -- src tests assist.json")[0] != 0, "no key is in the files git tracks", "a key is still in a tracked file: git grep standin-key-")
    tests_pass()


def check_4_1() -> None:
    contract = text_of("tests/contract/test_hosted_model.py")
    if need(contract, "tests/contract/test_hosted_model.py exists"):
        need("pytestmark = pytest.mark.contract" in contract or "@pytest.mark.contract" in contract, "the check is marked contract")
        need(sh("uv run pytest -m contract")[0] == 0, "the contract check passes for the pinned version", "uv run pytest -m contract fails: pin the version the stubs were recorded from")
        need(sh("uv run pytest -m contract", env={"BOOKING_CONTRACT_MODEL": "m-2026-11"})[0] != 0, "the contract check fails for m-2026-11, as it should", "the check passes for m-2026-11: it does not test the fence or the type of hours")
    try:
        model = json.loads(text_of("assist.json")).get("model")
    except json.JSONDecodeError:
        model = None
    need(model and model != "latest", f"assist.json pins a model version ({model})", "assist.json still says latest: pin a version")
    notes = text_of("notes/4.1-contract.md")
    if need(notes, "notes/4.1-contract.md exists"):
        need("m-2026-11" in notes, "the notes say what m-2026-11 breaks")
    tests_pass()


def check_4_3() -> None:
    m = measure("4.3")
    if m:
        need(m["comparisons"] == 120 and m["complete"] == 120, "every request keeps the input and both outputs", f"{m['comparisons']} comparisons for 120 requests: turn the shadow on")
        moved = [lang for lang, share in m["routing"].items() if 0 < share < 1]
        need(moved, f"one slice moved to the new path ({', '.join(moved)})", "no slice of traffic is on the new path yet: move a small share of one language")
    notes = text_of("notes/4.3-migration.md")
    if need(notes, "notes/4.3-migration.md exists"):
        need(re.search(r"\d+\s*%", notes), "the notes give agreement as percentages")
        need(re.search(r"roll(ed|ing)?[ -]?back|switch(ed)? back|set .* to 0", notes, re.I), "the notes say when you would move the slice back")
    tests_pass()


def check_4_2() -> None:
    workflow = text_of(".github/workflows/ci.yml")
    if need(workflow, ".github/workflows/ci.yml exists"):
        need("pull_request" in workflow, "the workflow runs on every pull request")
        for tool, what in (("pytest", "the tests"), ("mypy", "the type check"), ("bandit", "the security scan"), ("pip-audit", "the dependency audit")):
            need(re.search(rf"run:.*{tool}", workflow), f"a step runs {what} ({tool})")
        need(sh("git ls-files --error-unmatch .github/workflows/ci.yml")[0] == 0, "the workflow is committed")
    runs = [json.loads(line) for line in text_of(".ci/runs.jsonl").splitlines() if line.strip()]
    failed = [i for i, r in enumerate(runs) if not r["passed"] and any(s["exit"] != 0 and re.search("bandit|pip-audit", s["command"]) for s in r["steps"])]
    need(failed, "a pipeline run failed on the seeded vulnerable change, at a security step", "no recorded run failed at the scan or the audit: merge seeded/4.2 and run ../ci_local.py")
    need(failed and any(r["passed"] for r in runs[failed[0] + 1 :]), "a later run passed after the fix", "no run passed after the failing one: merge fix/4.2 and run ../ci_local.py again")
    need("shell=True" not in text_of("src/booking/archive.py") and text_of("src/booking/archive.py"), "the branch holds the seeded change and its fix")


def check_4_4() -> None:
    _, culprit = sh('git log start/4.4 --format=%h --grep="name the hours"')
    _, suspect = sh('git log start/4.4 --format=%h --grep="Split the peak"')
    new_tests = [f for f in sh("git status --porcelain --untracked-files=all tests")[1].split() + sh("git diff --name-only start/4.4 HEAD -- tests")[1].split() if f.startswith("tests/")]
    need(new_tests, f"a test reproduces the ticket ({', '.join(sorted(set(new_tests)))})", "write a test that fails because of ticket 0412")
    probe = "from datetime import datetime; from booking import seed; from booking.models import CustomerKind as K; from booking.pricing import quote; from booking.timeslots import Slot; print(quote(seed.VENUES[4], K.INDIVIDUAL, Slot(datetime(2026, 11, 10, 10), datetime(2026, 11, 10, 11, 30)), 4).base)"
    _, output = sh(f'uv run python -c "import sys; sys.path.insert(0, \'src\'); {probe}"')
    need(output.split()[-1:] == ["13500"], "an hour and a half costs an hour and a half again", f"the hire of 90 minutes on V-05 is {output.split()[-1:]} halalas, not 13500")
    tests_pass()
    notes = text_of("notes/4.4-diagnosis.md")
    if need(notes, "notes/4.4-diagnosis.md exists"):
        need(re.search(r"roll(ed|ing)?[ -]?back|revert|fix(ed|ing)?[ -]forward", notes, re.I), "it records the first decision: roll back or fix forward, and why", "start the note with the first decision: roll back or fix forward, and the reason")
        need(culprit and culprit in notes, "your diagnosis names the commit that bisection found", "name the first bad commit by its short id, as git bisect printed it")
        need(suspect in notes or "split the peak" in notes.lower(), "it compares with the agent's diagnosis", "say which commit the agent blamed, and what evidence each diagnosis rests on")
    need(events("4.4"), "transcript 4.4 exists", "run the agent with --name 4.4 after your own diagnosis")


CHECKS = {name[6:].replace("_", "."): function for name, function in list(globals().items()) if name.startswith("check_")}


def start(lab: str, discard: bool) -> int:
    if sh(f"git rev-parse -q --verify refs/tags/start/{lab}")[0] != 0:
        print(f"this repository has no tag start/{lab}. Labs: {', '.join(sorted(CHECKS))}. Build it with the kit's setup.py.")
        return 2
    dirty = sh("git status --porcelain")[1]
    if dirty and not discard:
        print("You have uncommitted work:\n" + dirty + "\nCommit it, or pass --discard to throw it away.")
        return 2
    if dirty:
        sh("git reset -q --hard")
        sh("git clean -q -fd")
    code, output = sh(f"git switch -q -C work/{lab} start/{lab}")
    if code != 0:
        print(output)
        return 2
    print(f"lab {lab}: you are on the branch work/{lab}, at the tag start/{lab} ({sh('git rev-parse --short HEAD')[1]})")
    return 0


def main() -> int:
    arguments = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(arguments) != 2 or arguments[0] not in ("start", "check") or arguments[1] not in CHECKS:
        print(__doc__)
        print("labs:", ", ".join(sorted(CHECKS)))
        return 2
    if sh("git rev-parse --show-toplevel")[0] != 0 or not (REPO / "src" / "booking").is_dir():
        print("Run this inside the booking-service folder.")
        return 2
    if arguments[0] == "start":
        return start(arguments[1], "--discard" in sys.argv)
    CHECKS[arguments[1]]()
    for line in passed:
        print("  ok    ", line)
    for line in problems:
        print("  TO DO ", line)
    print(f"\nlab {arguments[1]}: " + ("PASS" if not problems else f"{len(problems)} to do, {len(passed)} done"))
    return 0 if not problems else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
