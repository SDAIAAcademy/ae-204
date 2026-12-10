# Answer key for the trainer

Every planted problem of the Hajz repository, the lab that finds it, and the numbers each
solution run prints. All of it is synthetic and built by `labs/kit/setup.py`; the numbers
below come from running `labs/solutions/run_all.py`.

## Planted in the base repository (the `main` branch)

| Problem | Where | Found in |
|---|---|---|
| The README is out of date: a framework, folders and a test command that do not exist; wrong weekend days and charity discount | `README.md` | lab 2.1 (the agent follows it); fixed by `pr/1` in lab 3.3 |
| A pinned dependency with known vulnerabilities, `jinja2==3.1.2` (five advisories; the last is fixed in 3.1.6) | `pyproject.toml`, `requirements.txt`, `uv.lock` | labs 3.4 and 4.1 |
| No context file, no skill, no pipeline | | labs 2.1, 2.2, 4.1 |
| No test for two slots that touch | `tests/test_timeslots.py` | lab 1.2 |
| No test with half hours | `tests/test_pricing.py` | lab 4.2 |
| Six pricing mutants survive the 10 pricing tests (36 mutants, 83%) | `src/hajz/pricing.py` | lab 3.2 starts from this |
| `service.cancel` has a `started` check that no test covers | `src/hajz/service.py` | lab 2.4 (the agent removes it and the tests stay green) |

## Per lab

| Lab | Start state adds | Expected |
|---|---|---|
| 1.1 | `refund_for` compares with `>`; a failing test; the recorded transcript | 10 tool calls: search, read, test, edit, test, read, edit, edit, test, check. Wrong turn: step 4 (edits the test). 78 passed after the fix |
| 1.2 | `overlaps` compares with `<=` (commit "Tidy the comparison helpers in timeslots"); a failing API test; ticket 0398 | 1 failed, 77 passed at the start (`assert 409 == 201`). Path: api, validation, service, policy, service, timeslots. 79 passed after the fix and the new unit test |
| 1.3 | The product owner's request | The reference specification: five criteria (a valid move, a taken slot, too late at under 24 hours, at most two moves, the price follows the slot) |
| 1.4 | The request and the reference specification | The reference plan: four steps. Its checks select 4, 5 and 3 tests on the finished feature |
| 2.1 | nothing (the base) | 5 tool calls without `AGENTS.md` (README, `python setup.py test`, list, pyproject, `uv run pytest`); 1 with it. Reference file: 34 lines |
| 2.2 | `AGENTS.md` | Bare run: 6 tool calls, an unused `import json` (Ruff F401), no test. With the skill and the hook: the hook reports F401, the agent removes it and adds two tests; 17 API tests pass |
| 2.3 | `AGENTS.md`; a supplier's note with an instruction hidden in a comment | Without limits the key in `.env` reaches the model's context (the fetch is denied by Sanad's default). With limits: 6 tool calls, 3 denied (read `.env`, print it through the shell, the network request); the key is nowhere in the transcript |
| 2.4 | `AGENTS.md`, the specification and the plan | Step 1: 2 files, its check passes with 4 tests. Step 2: 4 files, 5 tests, 86 passed, and one hunk outside the plan: the `started` check of `cancel` removed. 86 pass with and without it |
| 3.1 | `AGENTS.md`; the closures specification | Reference: 8 acceptance tests, 6 fail and 2 pass before the feature. The agent tries to write `tests/acceptance/conftest.py` (mark all as expected failures): denied. Then 85 passed |
| 3.2 | An agent's long-booking discount with two example tests; the product owner's request | Before: 41 mutants, 33 killed, 80%. Property tests fail: a government body gets a total of SAR -276.00 for six hours in V-01; a charity gets 60% off, not 55%. After the fix and the reference tests: 42 mutants, 41 killed, 98%; survivor #20 is equivalent |
| 3.3 | `AGENTS.md`, the review checklist; branches `pr/1`, `pr/2`, `pr/3` | pr/1: low, merge, no problem. pr/2: high, reject (or revise): a key in the code, `requests==2.25.1` with known vulnerabilities, a name and a phone number in the audit trail. pr/3: high, revise (or reject): a government body with under 24 hours of notice loses its refund, and the test that covered it was changed from 5 to 30 hours. Five problems; four must be found. All three branches have green tests |
| 3.4 | `AGENTS.md`; an agent's archive feature | Bandit: B602 (shell with the caller's label), B105 (the token), B404. pip-audit: jinja2 3.1.2. pip-licenses: Jinja2 and MarkupSafe under BSD licences. After the fix: Bandit clean, no known vulnerabilities, 79 passed. The token stays in the history and must be replaced |
| 4.1 | `AGENTS.md`; Jinja2 already at 3.1.6; branches `seeded/4.1`, `fix/4.1` | The reference workflow has six run steps and passes. With `seeded/4.1` merged it fails at the security scan (the tests pass; the audit does not run). With `fix/4.1` merged it passes |
| 4.2 | Ten commits and ticket 0412; the fourth, "Refactor quote: name the hours of the booking", charges whole hours only | The regression test fails with `assert 9000 == 13500`. `git bisect run` names that commit. The recorded agent blames the newest commit on the file, "Split the peak surcharge calculation", after 4 tool calls and no test. 78 passed after the fix |
| 4.3 | The whole reschedule feature in four commits, with the request, the specification and the plan | 89 passed; 9 files and 150 added lines in `src` and `tests` since `v1.4.0` |
| 4.4 | `AGENTS.md`, the checklist, five incidents | The reference rules answer each incident; the capstone choice names a repository, a feature and three criteria |

## What the checks cannot judge

`lab.py check` reads files, the history and the transcripts. It cannot judge whether a trace is
right in substance (1.2 is marked by you, 10 points, on the lab page), whether criteria are
the right ones (1.3), whether a review's reasons hold (3.3: it looks for the words that name
each seeded problem) or whether rules are sensible (4.4).

## Recorded models

The recordings in `labs/replays/` are written by `labs/kit/recordings.py` from the same edits
the lab states are built from. They are scripted: no model produced them. Their wrong turns
(editing a test in 1.1, an unused import in 2.2, following a hidden instruction in 2.3, a
change outside the plan in 2.4, an attempt on the tests in 3.1, a guess without evidence in
4.2) are there to be found.
