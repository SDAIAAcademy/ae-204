---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.7.0"
lab: "1.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D1_4_scan_changes_dependencies.html"
---

# Lab 1.4 · Scan, audit and fix a vulnerable change

Scan the changes and dependencies, find the seeded vulnerability and secret, and fix both.

Day 1 · Session 4: Securing generated code

### Goal

An agent added a monthly archive of the utilisation report. Scan the change and the dependencies, find the vulnerability and the secret that were seeded, fix both, update the vulnerable dependency, and write down what a fix does not undo.

## What you need

- The workspace; the lab starts from `start/1.4`: the archive feature is the last commit, and its tests pass
- Bandit and pip-audit, already development dependencies. pip-audit needs a network connection: it asks a public advisory database
- AI policy: tutor. Read each finding yourself first; an assistant may explain a rule afterwards

### Scan the code; read each finding 6 min

```bash
# file: terminal
uv run ../lab.py start 1.4
git show --stat HEAD
uv run pytest
uv run bandit -r src -q
```

Bandit prints three findings in `src/booking/archive.py`, each with a rule number, a severity and a line. Open the file. For each finding decide: is it a real problem here, and who could reach that line? Follow the `label` from the route in `src/booking/api.py` to the line Bandit names.

### Audit the dependencies and their licences 4 min

```bash
# file: terminal
uv run pip-audit -r requirements.txt
uv run --with pip-licenses pip-licenses --packages Jinja2 MarkupSafe
```

Read the audit table: the package, its version, the identifier of each advisory, and the version that fixes it. Which is the lowest version that fixes all of them?

Then read the licence of each runtime dependency. A dependency is code the unit ships, so its licence is part of the review: a permissive licence (BSD, MIT, Apache) is fine for the booking service; a copyleft one, or none at all, goes to the maintainer before the merge.

### Fix the shell call and the token 8 min

In `src/booking/archive.py`:

- Compress the file without a shell: `gzip.compress` from the standard library writes the same copy
- Accept a label only if it is made of letters, digits, hyphen and underscore, in the module and in the route
- Read the token from the environment (`BOOKING_ARCHIVE_TOKEN`) and add the name, without a value, to `.env.example`

```bash
# file: terminal
uv run bandit -r src -q
uv run pytest
```

You may fix by hand or delegate the fix to the agent as one step with a check. Either way you read the diff.

### Update the dependency and the lock file 4 min

Change the pin of Jinja2 to the fixed version in `pyproject.toml` and in `requirements.txt`, then let uv rewrite the lock file.

```bash
# file: terminal
uv lock
uv run pip-audit -r requirements.txt
uv run pytest
```

### Write the findings; check 3 min

Write `notes/1.4-findings.md`: one line per finding with who found it, where, what it is and how you fixed it, and one line on the licences of the dependencies. Add what has to happen to the token, which your fix removed from the code and not from the history.

```bash
# file: terminal
git add -A
git commit -m "Archive without a shell or a token in the code"
uv run ../lab.py check 1.4
```

### ✱ Stretch

Show that the token is still in the history after your commit: `git log -S "booking-archive" --oneline` lists the commits that added or removed it, and `git show` of the first one prints it. Write the two things that must happen to the token at the archive service.

## Check yourself

1. Bandit rated the token low and the shell call high. Do you agree with both ratings for the booking service?
2. The tests passed before your fix and after it. What did they tell you about security?
3. Why is deleting the token from the file not the end of that finding?
