---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
lab: "4.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D4_3_write_pull_request.html"
---

# Lab 4.3 · A pull request description and a change note

Write a pull request description and a change note a maintainer can review in five minutes.

Day 4 · Session 3: Explaining a change

### Goal

The reschedule feature is finished: four plan steps, each a commit, most of it written by the agent. Write the pull request description and the change note so that the maintainer can review it in five minutes and the product owner can tell the venue staff what changed.

## What you need

- The workspace; the lab starts from `start/4.3`: the feature on top of `v1.4.0`, with `specs/reschedule.md` and `plans/reschedule.md`
- AI policy: tutor. The description is your own first attempt; an assistant may criticise it afterwards. You sign it

### Read the branch: commits, diff size, test results 5 min

```bash
# file: terminal
uv run ../lab.py start 4.3
git log --oneline v1.4.0..HEAD
git diff --stat v1.4.0 -- src tests
uv run pytest
uv run ruff check .
uv run mypy
```

Write down the facts you will state: how many tests pass and how many are new, which files changed, which one holds the rule. Every number in a description is one you have just seen on your screen.

### Write the description in five sections 12 min

Create `docs/pr-reschedule.md`, at most 450 words, with these headings:

- **What:** the change in behaviour, in two or three sentences a caller would understand
- **Why:** the request, and a link to `specs/reschedule.md`
- **How to review:** the files in the order to read them, and what to check in each against which criterion
- **How it was verified:** the commands you ran, with `uv run`, and their results; and what was not tested
- **Risk:** the review tier and why, and how to undo the change

Add a last short section on what an agent wrote, how it was reviewed, and what you rejected. Lab 2.4 was these same plan steps: you know what was rejected in step 2.

### Write the change note 4 min

Add an entry to `CHANGELOG.md` (create the file if it is missing) under "Unreleased": what a customer or a member of the venue staff can now do, the limits they will meet, in their words. No file names, no function names. At most 150 words in the file.

### Check and commit 4 min

```bash
# file: terminal
uv run ../lab.py check 4.3
git add -A
git commit -m "Describe the reschedule pull request"
```

### ✱ Stretch

Swap descriptions with a neighbour. Each of you has one minute with the other's text and then says, without looking: what to read first, and what was not tested. If they cannot, the text is not finished.

## Check yourself

1. Which sentence of your description could a reviewer check in ten seconds? Which one must they take on trust?
2. What did you write under "not tested", and was it uncomfortable to write?
3. Who reads the change note, and which word of your first draft would they not have understood?
