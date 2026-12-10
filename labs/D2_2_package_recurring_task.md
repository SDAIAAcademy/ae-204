---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
lab: "2.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D2_2_package_recurring_task.html"
---

# Lab 2.2 · A skill and a linter hook

Package a recurring task, adding an API endpoint, as a skill and add a hook that runs the linter after each edit.

Day 2 · Session 2: Skills and hooks

### Goal

Package a task the Hajz team does again and again, adding an API endpoint, as a skill the agent loads when it needs it. Add a hook that runs the linter after every edit, whatever the model decides.

## What you need

- The workspace; the lab starts from `start/2.2`, which already has an `AGENTS.md`
- Sanad with the recorded model `../replays/2.2.json`, or a hosted model
- AI policy: full

### Run the task with neither skill nor hook 5 min

```bash
# file: terminal
uv run ../lab.py start 2.2
uv run ../sanad.py --replay ../replays/2.2.json --name 2.2-bare
uv run ruff check .
git diff --stat
```

The agent reports success. Read what the linter says, and look at which files changed: what is missing that the maintainer would ask for in review? Then undo the run: `git reset --hard`.

### Write the add-endpoint skill 9 min

A skill is a folder with a `SKILL.md`. Its front matter has a name and a description; the agent sees only those two lines until it decides to load the skill. Create `.agents/skills/add-endpoint/SKILL.md`:

```markdown
<!-- file: .agents/skills/add-endpoint/SKILL.md -->
---
name: add-endpoint
description: Adds one HTTP route to the Hajz API. Use when ...
---

# Add an endpoint to Hajz

1. Read src/hajz/api.py. A route is one line in Api.routes and ...
```

Write the steps you would give a new colleague: where a route and its handler go, that rules belong in the service and not in the handler, what a staff route starts with, which two tests every route gets, and which commands to run at the end. Read `src/hajz/api.py` for the facts.

### Add a hook that lints after each edit 4 min

A hook is a command the harness runs by itself. Create `.sanad/config.json`; `{path}` is replaced by the file that was edited.

```json
// file: .sanad/config.json
{
  "hooks": {"after_edit": ["uv run ruff check {path}"]}
}
```

```bash
# file: terminal
git add -A
git commit -m "Add the add-endpoint skill and a lint hook"
```

### Run again; read the hook in the transcript 5 min

```bash
# file: terminal
uv run ../sanad.py --replay ../replays/2.2.json --name 2.2
```

Find three things in the run: the call that loads the skill, the first line that starts with `hook` and what it reported, and what the agent did about it. The result of the hook goes back to the model with the result of the edit.

### Check and commit 2 min

```bash
# file: terminal
git add -A
git commit -m "Add GET /customers/<id>/bookings"
uv run ../lab.py check 2.2
```

### ✱ Stretch

Add a second hook, `uv run mypy`, and run the task again from `start/2.2` with your skill and config. It checks the whole package after every edit. Is the time worth it after each edit, or does it belong at the end of the task?

## Check yourself

1. Why does the linter rule belong in a hook and not as a sentence in the skill?
2. What does the agent know about your skill before it loads it?
3. Which instruction of your skill would be wrong in the context file, and why?
