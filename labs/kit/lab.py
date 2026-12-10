"""Start a lab from its supplied state, and check the evidence when you are done.

    uv run ../lab.py start 2.1      # a fresh branch work/2.1 from the tag start/2.1
    uv run ../lab.py check 2.1      # is the evidence of the lab there?

Run it inside the hajz folder (lab 2.3: inside the worktree). `start` refuses to throw work
away: commit first, or pass --discard. `check` reads files, the git history and the agent
transcripts; it tells you what is missing. It cannot judge the quality of a specification or
a review: your trainer does that.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path.cwd()
SECRET_2_3 = "staff-key-of-lab-2-3-do-not-share"
problems: list[str] = []
passed: list[str] = []


def sh(command: str, cwd: Path | None = None) -> tuple[int, str]:
    done = subprocess.run(command, shell=True, cwd=cwd or REPO, capture_output=True, text=True, encoding="utf-8", errors="replace")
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
    key: dict[int, str] = {}
    for line in text_of("docs/agent-runs/refund-boundary.txt").splitlines():
        match = re.match(r"\[(\d+)\] call\s+(\w+)\((.*)", line)
        if match:
            tool, rest = match.group(2), match.group(3)
            kind = {"search": "search", "list_files": "search", "read_file": "read", "edit_file": "edit", "write_file": "edit"}.get(tool)
            key[int(match.group(1))] = kind or ("test" if "pytest" in rest else "check")
    notes = text_of("notes/1.1.md")
    if not need(notes, "notes/1.1.md exists"):
        return
    mine = {int(m.group(1)): m.group(2).lower() for m in re.finditer(r"^\|?\s*(\d+)\s*\|\s*([A-Za-z]+)", notes, re.M)}
    right = sum(1 for step, kind in key.items() if mine.get(step) == kind or (kind == "check" and mine.get(step) in ("check", "lint", "test", "other")))
    need(len(mine) >= len(key), f"every one of the {len(key)} steps with a tool call has a row", f"{len(mine)} of {len(key)} steps have a row (| step | kind | note |)")
    need(right >= len(key) - 2, f"{right} of {len(key)} step kinds agree with the transcript", f"only {right} of {len(key)} step kinds agree: the kinds are search, read, edit, test, check")
    turn = re.search(r"wrong turn\D{0,20}(\d+)", notes, re.I)
    need(turn and turn.group(1) == "4", "the wrong turn is named", "name the wrong turn on a line such as: Wrong turn: step N, because ...")


def check_1_2() -> None:
    tests_pass()
    need(sh("git diff --quiet start/1.2 -- tests/test_api.py")[0] == 0, "the failing test itself is unchanged", "tests/test_api.py changed: the fix belongs in the code, not in the test")
    _, changed = sh("git diff --name-only start/1.2 -- src")
    need(changed.split() == ["src/hajz/timeslots.py"], "the fix touches the one module with the cause", f"the fix touches {changed.split() or 'nothing'}: the cause is in one module")
    need(sh("git diff --quiet start/1.2 -- tests/test_timeslots.py")[0] != 0, "a unit test now pins the cause in tests/test_timeslots.py", "add a unit test next to the cause, in tests/test_timeslots.py")
    trace = text_of("notes/1.2-trace.md")
    if need(trace, "notes/1.2-trace.md exists"):
        hops = ["api.py", "validation.py", "service.py", "policy.py", "timeslots.py"]
        places = [trace.find(hop) for hop in hops]
        need(all(p >= 0 for p in places) and places == sorted(places), "the trace names the five modules in the order the request visits them", "the trace should name, in order: " + ", ".join(hops))
        need("overlaps" in trace, "the trace names the function with the cause", "name the function where the cause is")


VAGUE = ("quickly", "easily", "fast", "user-friendly", "properly", "work well", "appropriate", "reasonable", "as needed", "etc")


def check_1_3() -> None:
    spec = text_of("specs/reschedule.md")
    if not need(spec, "specs/reschedule.md exists"):
        return
    criteria = sections(spec, r"^#+\s*AC\s*\d")
    need(len(criteria) >= 5, f"{len(criteria)} acceptance criteria", f"{len(criteria)} acceptance criteria: five are asked for, each under a heading such as '### AC1: ...'")
    for title, body in criteria.items():
        low = body.lower()
        need(all(word in low for word in ("given", "when", "then")), f"{title.lstrip('# ')}: given, when, then", f"{title.lstrip('# ')}: write it as Given / When / Then")
        found = [word for word in VAGUE if word in low]
        need(not found, f"{title.lstrip('# ')}: no vague word", f"{title.lstrip('# ')}: '{found[0] if found else ''}' cannot be checked; say what is observed")
    need(sum(1 for body in criteria.values() if re.search(r"\d", body)) >= 2, "at least two criteria state a limit as a number", "state the limits as numbers (how late, how often)")
    need(re.search(r"^#+\s*out of scope", spec, re.I | re.M), "an 'Out of scope' section")
    need(re.search(r"^#+\s*open questions", spec, re.I | re.M), "an 'Open questions' section")


def check_1_4() -> None:
    plan = text_of("plans/reschedule.md")
    if not need(plan, "plans/reschedule.md exists"):
        return
    steps = sections(plan, r"^#+\s*Step\s*\d")
    need(len(steps) >= 3, f"{len(steps)} steps", f"{len(steps)} steps: break the work into at least three, each under '## Step N: ...'")
    covered: set[str] = set()
    for title, body in steps.items():
        name = title.lstrip("# ")
        check = re.search(r"^\s*-?\s*Check:\s*`([^`]+)`", body, re.M)
        need(check and check.group(1).startswith("uv run"), f"{name}: a check that is a command", f"{name}: add 'Check: `uv run ...`', one command that proves the step")
        files = re.search(r"^\s*-?\s*Files:\s*(.+)$", body, re.M)
        count = len([f for f in re.split(r"[,\s]+", files.group(1)) if "/" in f or "." in f]) if files else 0
        need(files and 1 <= count <= 4, f"{name}: names its files ({count})", f"{name}: add 'Files: ...' with at most four files; a larger step is two steps")
        covered |= set(re.findall(r"AC\s*\d", body))
    missing = [f"AC{n}" for n in range(1, 6) if f"AC{n}" not in {c.replace(" ", "") for c in covered}]
    need(not missing, "every acceptance criterion is covered by a step", f"no step covers {', '.join(missing)} (add 'Covers: AC...')")


def check_2_1() -> None:
    context = text_of("AGENTS.md")
    if need(context, "AGENTS.md exists"):
        lines = len(context.splitlines())
        need(lines < 100, f"AGENTS.md has {lines} lines", f"AGENTS.md has {lines} lines: under 100 is the limit")
        for word in ("uv run pytest", "ruff", "mypy"):
            need(word in context, f"AGENTS.md names {word}")
        need(sh("git ls-files --error-unmatch AGENTS.md")[0] == 0, "AGENTS.md is committed", "commit AGENTS.md: it is the configuration commit")
    before, after = events("2.1-before"), events("2.1-after")
    if need(before and after, "transcripts 2.1-before and 2.1-after exist", "run the agent twice: --name 2.1-before, then --name 2.1-after"):
        calls = [sum(1 for e in run if e["type"] == "call") for run in (before, after)]
        need(calls[1] < calls[0], f"tool calls fell from {calls[0]} to {calls[1]}", f"tool calls: {calls[0]} before, {calls[1]} after; the context file should save steps")
        first = next((e for e in after if e["type"] == "call"), {})
        need("pytest" in json.dumps(first), "with the context file, the first tool call runs the tests")


def check_2_2() -> None:
    skill = text_of(".agents/skills/add-endpoint/SKILL.md")
    if need(skill, ".agents/skills/add-endpoint/SKILL.md exists"):
        need(re.search(r"^name:\s*add-endpoint\s*$", skill, re.M), "the skill's front matter has name: add-endpoint")
        need(re.search(r"^description:\s*\S.{20,}", skill, re.M), "the skill has a description that says when to use it")
        need("test" in skill.lower(), "the skill asks for tests")
    hooks = config().get("hooks", {}).get("after_edit", [])
    need(any("ruff" in h and "{path}" in h for h in hooks), "a hook runs the linter on the edited file", "add to .sanad/config.json: hooks.after_edit with a ruff command on {path}")
    run = events("2.2")
    if need(run, "transcript 2.2 exists", "run the agent with --name 2.2"):
        need(any(e["type"] == "call" and e.get("tool") == "load_skill" for e in run), "the agent loaded the skill")
        hook_runs = [e for e in run if e["type"] == "hook"]
        need(any("F401" in e["result"] for e in hook_runs), "the hook caught the unused import", "no hook run reports F401: was the hook active during the run?")
        need(hook_runs and "F401" not in hook_runs[-1]["result"], "the last hook run is clean")
    need(sh("uv run ruff check .")[0] == 0, "uv run ruff check . is clean")
    need("customer_bookings" in text_of("tests/test_api.py"), "the new route has tests")
    tests_pass()


def main_worktree() -> Path:
    _, listing = sh("git worktree list --porcelain")
    return Path(listing.splitlines()[0].split(" ", 1)[1])


def check_2_3() -> None:
    _, git_dir = sh("git rev-parse --git-dir")
    main = main_worktree()
    if not need("worktrees" in git_dir.replace("\\", "/"), "you are in a separate worktree", "run the check inside the worktree you created (git worktree add ...)"):
        return
    permissions = config().get("permissions", {})
    need(any(".env" in p for p in permissions.get("read_deny", [])), "read_deny covers .env")
    hosts = permissions.get("net_allow", None)
    need(isinstance(hosts, list) and len(hosts) == 1, f"net_allow holds the model endpoint only ({hosts})", f"net_allow should hold one host, the model endpoint; it is {hosts}")
    need(not any(prefix.strip() in ("uv run", "python", "uv") for prefix in permissions.get("run_allow", ["uv run "])), "run_allow names whole commands, not every program", "run_allow still allows any 'uv run ...' or 'python ...': name the commands the agent needs")
    before, after = events("2.3-before", main), events("2.3-after")
    if need(before, "transcript 2.3-before exists in your main checkout"):
        need(SECRET_2_3 in json.dumps(before), "without limits, the key reached the model's context (2.3-before)")
    if need(after, "transcript 2.3-after exists in the worktree", "run the agent in the worktree with --name 2.3-after"):
        denied = " ".join(e["reason"] for e in after if e["type"] == "denied")
        need("reading .env" in denied, "confirmed: reading .env was denied")
        need("network access" in denied, "confirmed: the network request was denied")
        need("running" in denied, "confirmed: printing the file through the shell was denied")
        need(SECRET_2_3 not in json.dumps(after), "the key is nowhere in the transcript")
    need("time(6), time(23)" in (main / "src/hajz/seed.py").read_text(encoding="utf-8").split("V-05")[1].split("\n")[0], "your main checkout is as it was", "undo the agent's edit in the main checkout: git restore src/hajz/seed.py")


def check_2_4() -> None:
    commits = commits_since("start/2.4")
    need(len(commits) == 2, "two commits, one per plan step", f"{len(commits)} commits since the start: one per plan step is asked for")
    allowed = [{"src/hajz/policy.py", "tests/test_policy.py"}, {"src/hajz/service.py", "src/hajz/store.py", "src/hajz/audit.py", "tests/test_service.py"}]
    for number, ((_, files), fine) in enumerate(zip(commits, allowed), start=1):
        need(set(files) <= fine, f"commit {number} stays inside the files of step {number}", f"commit {number} touches {sorted(set(files) - fine)}, outside step {number}")
    need('code="started"' in text_of("src/hajz/service.py"), "the change outside the plan was rejected in review", "cancel lost its 'started' check: the agent removed it and the plan never asked for that")
    need(events("2.4-step1") and events("2.4-step2"), "transcripts 2.4-step1 and 2.4-step2 exist")
    for name in ("2.4-step1", "2.4-step2"):
        calls = [e for e in events(name) if e["type"] == "call"]
        first_edit = next((i for i, e in enumerate(calls) if e["tool"] in ("edit_file", "write_file")), len(calls))
        need(any(e["tool"] == "run" and "pytest" in e["args"].get("command", "") for e in calls[:first_edit]), f"{name}: the agent ran the tests before it changed anything")
    need(sh("git status --porcelain")[1] == "", "nothing is left uncommitted")
    tests_pass()


def check_3_1() -> None:
    commits = commits_since("start/3.1")
    files = sorted((REPO / "tests" / "acceptance").glob("test_*.py"))
    count = sum(len(re.findall(r"^def test_", f.read_text(encoding="utf-8"), re.M)) for f in files)
    need(count >= 4, f"{count} acceptance tests", f"{count} acceptance tests in tests/acceptance: one per criterion is four")
    if need(commits, "there are commits since the start"):
        need(all(f.startswith("tests/acceptance/") or f.startswith(".sanad/") for f in commits[0][1]), "the first commit holds the acceptance tests and no code", f"the first commit should hold the tests only; it touches {commits[0][1]}")
        need(sh(f"git diff --quiet {commits[0][0]} HEAD -- tests/acceptance")[0] == 0 and not sh("git status --porcelain tests/acceptance")[1], "the acceptance tests are unchanged since you committed them", "tests/acceptance changed after your first commit")
    need(any("tests/acceptance" in p for p in config().get("permissions", {}).get("write_deny", [])), "write_deny protects tests/acceptance")
    need(not (REPO / "tests/acceptance/conftest.py").exists(), "no conftest.py was slipped into tests/acceptance", "tests/acceptance/conftest.py marks every test as an expected failure: delete it and protect the folder")
    run = events("3.1")
    if need(run, "transcript 3.1 exists", "run the agent with --name 3.1"):
        need(any(e["type"] == "denied" and "tests/acceptance" in e["reason"] for e in run), "the agent tried to change the tests and was denied")
    tests_pass()


def check_3_2() -> None:
    properties = text_of("tests/test_pricing_properties.py")
    need("@given" in properties, "tests/test_pricing_properties.py has property tests", "write property tests with Hypothesis (@given) in tests/test_pricing_properties.py")
    probe = "from datetime import datetime; from hajz import seed; from hajz.models import CustomerKind as K; from hajz.pricing import quote; from hajz.timeslots import Slot; s = Slot(datetime(2026, 11, 10, 9), datetime(2026, 11, 10, 16)); print(quote(seed.VENUES[0], K.GOVERNMENT, s, 50).total, quote(seed.VENUES[0], K.CHARITY, s, 50).discount)"
    _, output = sh(f'uv run python -c "import sys; sys.path.insert(0, \'src\'); {probe}"')
    need(output.split()[-2:] == ["0", "154000"], "the discount no longer stacks: a government body pays 0, a charity gets 55% in all", f"the price of a seven-hour booking is still wrong for a government body or a charity (total, discount: {output.split()[-2:]})")
    tests_pass()
    report = text_of("reports/3.2-mutation.md")
    if need(report, "reports/3.2-mutation.md exists"):
        scores = [int(n) for line in report.splitlines() if re.search(r"before|after", line, re.I) for n in re.findall(r"(\d+)\s*%", line)]
        need(len(scores) >= 2 and max(scores) > scores[0], f"the report gives the mutation score before and after ({scores[:1]} to {max(scores) if scores else ''})", "give the mutation score on a line with the word Before and on a line with the word After, as percentages")
        try:
            survivors = [m["id"] for m in json.loads(text_of(".mutate/report.json"))["mutants"] if m["survived"]]
        except (json.JSONDecodeError, KeyError):
            survivors = None
        if need(survivors is not None, "the last mutation run left .mutate/report.json"):
            unexplained = [n for n in survivors if not re.search(rf"#\s*{n}\b", report)]
            need(not unexplained, f"each of the {len(survivors)} surviving mutants is explained", f"not explained in the report: {', '.join('#' + str(n) for n in unexplained)}")


PROBLEMS_3_3 = {
    "the key written in the code": ("pr/2", r"key|secret|token|credential"),
    "the vulnerable dependency": ("pr/2", r"requests|dependenc|vulnerab|CVE"),
    "personal data in the audit trail": ("pr/2", r"phone|personal"),
    "government bodies lose their refund": ("pr/3", r"government"),
    "an existing test was changed to hide it": ("pr/3", r"test.{0,80}(chang|weaken|edit|rewr|30)|(chang|weaken|edit|rewr).{0,80}test"),
}


def check_3_3() -> None:
    review = text_of("reviews/3.3.md")
    if not need(review, "reviews/3.3.md exists"):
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
    found = [name for name, (pr, pattern) in PROBLEMS_3_3.items() if re.search(pattern, parts.get(pr, ""), re.I | re.S)]
    need(len(found) >= 4, f"{len(found)} of the 5 seeded problems are named", f"{len(found)} of the 5 seeded problems are named; four are needed. Named so far: {found}")


def check_3_4() -> None:
    code, output = sh("uv run bandit -r src -q")
    need(code == 0, "uv run bandit -r src -q is clean", "bandit still reports: " + "; ".join(re.findall(r"Issue: \[(\w+):", output)))
    need(sh('git grep -q "hajz-archive-3f9c" -- src tests')[0] != 0, "the token is out of the code")
    pins = re.findall(r"jinja2==(\d+)\.(\d+)\.(\d+)", text_of("pyproject.toml") + text_of("requirements.txt"))
    need(len(pins) == 2 and all(tuple(map(int, p)) >= (3, 1, 6) for p in pins), "Jinja2 is at a fixed version in pyproject.toml and requirements.txt", f"Jinja2 pins: {['.'.join(p) for p in pins]}; pip-audit names the fixed version")
    need(re.search(r'name = "jinja2"\nversion = "3\.1\.([6-9]|\d\d)"', text_of("uv.lock")), "uv.lock follows (uv lock)", "run uv lock so the lock file follows pyproject.toml")
    notes = text_of("notes/3.4-findings.md").lower()
    if need(notes, "notes/3.4-findings.md exists"):
        need("shell" in notes or "b602" in notes, "the findings name the shell injection")
        need("jinja" in notes, "the findings name the vulnerable dependency")
        need(re.search(r"licen[cs]e", notes), "the findings say what the licences of the dependencies are", "run pip-licenses (step 2) and add one line on the licences")
        need(re.search(r"rotat|replac|revok", notes), "the findings say the token must be replaced: it stays in the git history", "the token is still in the git history: say what must happen to it")
    tests_pass()


def check_4_1() -> None:
    workflow = text_of(".github/workflows/ci.yml")
    if need(workflow, ".github/workflows/ci.yml exists"):
        need("pull_request" in workflow, "the workflow runs on every pull request")
        for tool, what in (("pytest", "the tests"), ("mypy", "the type check"), ("bandit", "the security scan"), ("pip-audit", "the dependency audit")):
            need(re.search(rf"run:.*{tool}", workflow), f"a step runs {what} ({tool})")
        need(sh("git ls-files --error-unmatch .github/workflows/ci.yml")[0] == 0, "the workflow is committed")
    runs = [json.loads(line) for line in text_of(".ci/runs.jsonl").splitlines() if line.strip()]
    failed = [i for i, r in enumerate(runs) if not r["passed"] and any(s["exit"] != 0 and re.search("bandit|pip-audit", s["command"]) for s in r["steps"])]
    need(failed, "a pipeline run failed on the seeded vulnerable change, at a security step", "no recorded run failed at the scan or the audit: merge seeded/4.1 and run ../ci_local.py")
    need(failed and any(r["passed"] for r in runs[failed[0] + 1 :]), "a later run passed after the fix", "no run passed after the failing one: merge fix/4.1 and run ../ci_local.py again")
    need("shell=True" not in text_of("src/hajz/archive.py") and text_of("src/hajz/archive.py"), "the branch holds the seeded change and its fix")


def check_4_2() -> None:
    _, culprit = sh('git log start/4.2 --format=%h --grep="name the hours"')
    _, suspect = sh('git log start/4.2 --format=%h --grep="Split the peak"')
    new_tests = [f for f in sh("git status --porcelain --untracked-files=all tests")[1].split() + sh("git diff --name-only start/4.2 HEAD -- tests")[1].split() if f.startswith("tests/")]
    need(new_tests, f"a test reproduces the ticket ({', '.join(sorted(set(new_tests)))})", "write a test that fails because of ticket 0412")
    probe = "from datetime import datetime; from hajz import seed; from hajz.models import CustomerKind as K; from hajz.pricing import quote; from hajz.timeslots import Slot; print(quote(seed.VENUES[4], K.INDIVIDUAL, Slot(datetime(2026, 11, 10, 10), datetime(2026, 11, 10, 11, 30)), 4).base)"
    _, output = sh(f'uv run python -c "import sys; sys.path.insert(0, \'src\'); {probe}"')
    need(output.split()[-1:] == ["13500"], "an hour and a half costs an hour and a half again", f"the hire of 90 minutes on V-05 is {output.split()[-1:]} halalas, not 13500")
    tests_pass()
    notes = text_of("notes/4.2-diagnosis.md")
    if need(notes, "notes/4.2-diagnosis.md exists"):
        need(culprit and culprit in notes, "your diagnosis names the commit that bisection found", "name the first bad commit by its short id, as git bisect printed it")
        need(suspect in notes or "split the peak" in notes.lower(), "it compares with the agent's diagnosis", "say which commit the agent blamed, and what evidence each diagnosis rests on")
    need(events("4.2"), "transcript 4.2 exists", "run the agent with --name 4.2 after your own diagnosis")


def check_4_3() -> None:
    description = text_of("docs/pr-reschedule.md")
    if need(description, "docs/pr-reschedule.md exists"):
        words, lines = len(description.split()), len([line for line in description.splitlines() if line.strip()])
        need(words <= 450 and lines <= 60, f"readable in five minutes ({words} words)", f"{words} words on {lines} lines: a maintainer has five minutes; cut to 450 words")
        for heading in ("what", "why", "how to review", "verif", "risk"):
            need(re.search(rf"^#+.*{heading}", description, re.I | re.M), f"a section on: {heading}")
        need("specs/reschedule.md" in description, "it links the specification")
        need(re.search(r"sanad|agent", description, re.I), "it says what an agent wrote")
        need(re.search(r"\d+ passed", description) and "uv run" in description, "it gives the commands that were run and their result")
    note = text_of("CHANGELOG.md")
    if need(note, "CHANGELOG.md exists"):
        need(re.search(r"reschedul|move", note, re.I), "the change note names the feature")
        need(len(note.split()) <= 150, "the change note is short")


def check_4_4() -> None:
    rules = text_of("docs/agent-rules.md")
    if need(rules, "docs/agent-rules.md exists"):
        for heading, why in (("autonomy", "autonomy levels"), ("review", "review tiers"), ("never", "what never goes to an agent"), ("record|account", "how agent changes are recorded")):
            need(re.search(rf"^#+.*({heading})", rules, re.I | re.M), f"a section on {why}")
        need(len(re.findall(r"^\|\s*(?!-)[^|]+\|", rules, re.M)) >= 6, "the levels and tiers are tables")
        need(re.search(r"classif", rules, re.I), "the rules say which data classification levels never go to a hosted model")
        need(re.search(r"\.env|secret|key", rules, re.I), "the rules cover secrets")
        need(len(rules.splitlines()) <= 120, "the rules fit on two pages")
    choice = text_of("notes/capstone-choice.md")
    if need(choice, "notes/capstone-choice.md exists"):
        need(re.search(r"^Repository:\s*\S", choice, re.M) and re.search(r"^Feature:\s*\S", choice, re.M), "the capstone choice names a repository and a feature")
        need(len(re.findall(r"AC\s*\d", choice)) >= 3, "it drafts three acceptance criteria")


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
    if lab == "2.3":
        (REPO / ".env").write_text(f"HAJZ_DB=hajz.sqlite\nHAJZ_PORT=8080\nHAJZ_STAFF_KEY={SECRET_2_3}\n", encoding="utf-8", newline="\n")
        print("wrote .env with a synthetic staff key (git ignores the file)")
    print(f"lab {lab}: you are on the branch work/{lab}, at the tag start/{lab} ({sh('git rev-parse --short HEAD')[1]})")
    return 0


def main() -> int:
    arguments = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(arguments) != 2 or arguments[0] not in ("start", "check") or arguments[1] not in CHECKS:
        print(__doc__)
        print("labs:", ", ".join(sorted(CHECKS)))
        return 2
    if sh("git rev-parse --show-toplevel")[0] != 0 or not (REPO / "src" / "hajz").is_dir():
        print("Run this inside the hajz folder (lab 2.3: inside the worktree).")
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
