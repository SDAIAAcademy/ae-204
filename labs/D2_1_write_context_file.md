---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
lab: "2.1"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D2_1_write_context_file.html"
---

# Lab 2.1 · A context file under 100 lines

Write a context file of under 100 lines with build, test and style commands and run an agent against it.

Day 2 · Session 1: Context files that stay short

### Goal

Write a context file for Hajz, `AGENTS.md`, under 100 lines, with the build, test and style commands. Run the same task before and after, and count what the file saved.

## What you need

- The workspace (`hajz-labs/hajz`); the lab starts from the tag `start/2.1`
- The agent Sanad (`../sanad.py`) with the recorded model `../replays/2.1.json`, or a hosted model if you have a key (see `labs/README.md`)
- AI policy: full. You write the context file; an agent may help you check it

### Run the agent with no context file 5 min

Hajz has no context file, and its README is out of date. Give the agent a plain task and watch how it finds the test command.

```bash
# file: terminal
uv run ../lab.py start 2.1
uv run ../sanad.py --replay ../replays/2.1.json --name 2.1-before
```

Count the tool calls on the last line of the run. Which of them were spent finding out something a colleague would have told a new developer on day one?

### Write AGENTS.md: commands, layout, rules 12 min

Create `AGENTS.md` in the repository root. Three short parts, each a list:

- **Commands:** the tests (all, and one file), the linter, the type checker. Try each one yourself before you write it down
- **Layout:** one line per module that matters, saying what may and may not happen there. `docs/architecture.md` has the facts
- **Rules:** what a new developer gets wrong here: money in halalas, half-open slots, never edit a test to make it pass, where the price rules are decided

```bash
# file: terminal
uv run pytest
uv run ruff check .
uv run mypy
```

Leave out what the agent can read in the code (the list of routes, the venues) and what changes every week. Under 100 lines; the reference has 34.

### Run the same task again and compare 5 min

```bash
# file: terminal
uv run ../sanad.py --replay ../replays/2.1.json --name 2.1-after
uv run ../sanad.py --render .sanad/transcripts/2.1-before.jsonl
```

The agent reads `AGENTS.md` into its instructions at the start of every run. Compare the two transcripts: how many tool calls now, and what is the first one?

### Check and commit 3 min

```bash
# file: terminal
git add AGENTS.md
git commit -m "Add AGENTS.md for coding agents"
uv run ../lab.py check 2.1
```

This commit is the configuration commit of your course evidence.

### ✱ Stretch

The README still tells people to run a framework and a test command that do not exist. Correct it so that people and agents read the same facts, and remove from `AGENTS.md` the sentence that says the README is out of date.

## Check yourself

1. Which single line of your file saved the most steps?
2. Name one thing you left out on purpose, and why.
3. Who updates this file when the test command changes, and how would anyone notice that it is stale?
