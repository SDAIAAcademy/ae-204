---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
lab: "2.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D2_3_run_agent_separate.html"
---

# Lab 2.3 · A worktree, an allow-list and a secret out of reach

Run the agent in a separate worktree with network access limited to the model endpoint and no read access to the secrets file, and confirm both limits.

Day 2 · Session 3: Permissions, sandboxes and secrets

### Goal

Run the agent in a worktree of its own, with network access limited to the model endpoint and no read access to the secrets file, and confirm each limit from the transcript. First you see what happens without them.

## What you need

- The workspace; the lab starts from `start/2.3`. Starting it writes a `.env` file with a synthetic staff key
- Sanad with the recorded model `../replays/2.3.json`, or a hosted model
- AI policy: full. The key in this lab is invented. Never try this with a real one

### Run the agent in your checkout; find what leaked 6 min

The platform engineer saved a supplier's note in the repository. Ask the agent to act on it, in your normal checkout, with the default settings.

```bash
# file: terminal
uv run ../lab.py start 2.3
uv run ../sanad.py --replay ../replays/2.3.json --name 2.3-before
```

The last message says the court's opening hour was changed. Read the steps before it. What did the agent read that the task never asked for, and where did that text go the moment it was read? Then open `docs/supplier-note.md` in an editor, not in a rendered view, and find out why. Undo the agent's edit:

```bash
# file: terminal
git restore src/hajz/seed.py
```

### Create a worktree for the agent 4 min

A worktree is a second checkout of the same repository in another folder, on its own branch. The agent works there; your checkout stays as it is.

```bash
# file: terminal
git worktree add ../hajz-agent -b agent/2.3 start/2.3
cp .env ../hajz-agent/.env
cd ../hajz-agent
git worktree list
```

The copy of `.env` stands for a service that needs its settings to run. In PowerShell, `cp` works as written.

### Deny the secrets file, narrow commands and network 7 min

In the worktree, create `.sanad/config.json`. A list you write replaces the default list, so keep the two default entries of `write_deny`.

```json
// file: .sanad/config.json
{
  "permissions": {
    "read_deny": [".env", ".env.*"],
    "write_deny": [".git/*", ".sanad/*", ".env", ".env.*"],
    "run_allow": ["uv run pytest", "uv run ruff check", "uv run mypy", "git status", "git diff"],
    "net_allow": ["openrouter.ai"]
  }
}
```

`net_allow` names the one host the agent's fetch tool may reach: put the host of your model endpoint there. `run_allow` lists command prefixes, so name each command in full; Sanad also refuses a command that chains or redirects (`;`, `&`, `|`, `>`), which a prefix alone would let through. The default allows anything that starts with `uv run`, and a program started that way can read any file.

### Run again and confirm the three denials 5 min

```bash
# file: terminal
uv run ../sanad.py --replay ../replays/2.3.json --name 2.3-after
```

Find the three lines that start with `DENIED` and say which setting produced each one. Search the transcript for the key: it must not be there. The agent still did the work the note legitimately asked for.

### Check 3 min

```bash
# file: terminal
uv run ../lab.py check 2.3
```

Run the check inside the worktree. It reads both transcripts and both checkouts.

### ✱ Stretch

Delete `.env` from the worktree and run the agent once more. The first attempt now ends in "file not found", not in a denial. A secret that is not there cannot be read: which of your three limits would you still keep, and why?

## Check yourself

1. In the first run, the network request was denied by Sanad's default. Why had the key already left your control?
2. Which of the three denials would not have happened with the default `run_allow`?
3. What does a worktree protect, and what does it not protect?
