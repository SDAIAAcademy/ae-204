---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
lab: "4.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D4_4_draft_team_s.html"
---

# Lab 4.4 · The team's agent-use rules

Draft the team's agent-use rules: autonomy levels, review tiers and what never goes to an agent, then choose the capstone feature.

Day 4 · Session 4: Team rules for agent use

### Goal

Draft the Hajz team's rules for working with coding agents: autonomy levels, review tiers, and what never goes to an agent or a hosted model. Then choose the feature of your capstone and draft its first criteria.

## What you need

- The workspace; the lab starts from `start/4.4`, with `docs/incidents.md`, the five things that went wrong with agents this quarter, and `docs/review-checklist.md`
- The three capstone repositories described in `labs/capstone/README.md` of the course
- AI policy: tutor. The rules are a team decision; work in pairs, and let an assistant criticise the draft afterwards

### Read the quarter's five incidents 3 min

```bash
# file: terminal
uv run ../lab.py start 4.4
cat docs/incidents.md
```

You have met all five this week. For each one, note in a word what was missing: a rule, a limit, a check or a habit.

### Draft autonomy levels and review tiers 8 min

Create `docs/agent-rules.md`, at most 120 lines. Start with two tables.

```markdown
<!-- file: docs/agent-rules.md -->
## Autonomy levels

| Level | The agent may | Used for | A person |
|---|---|---|---|
| 0 Off | nothing | ... | does the work |
| 1 Suggest | read and propose a diff | ... | applies each change |

## Review tiers

| Tier | The change touches | Review |
|---|---|---|
| Low | ... | ... |
```

Say for each level which kind of work it is used for on Hajz, and what the person does. Tie the tiers to the checklist of Day 3. Add where an agent works and what it may read, run and reach.

### Write what never goes to an agent; how changes are recorded 6 min

Two more sections:

- **What never goes to an agent or a hosted model:** secrets; personal data of customers; data above the classification level your organisation allows for hosted services; and the decisions that stay with a person
- **Record and accountability:** how a commit shows that an agent wrote it, who owns it, and where the transcript is kept

Write rules a colleague could break and be shown the line, not intentions.

### Choose the capstone feature; draft three criteria 6 min

Create `notes/capstone-choice.md`. Choose one of the three repositories (Hajz, Mawqif or Dawr) and one feature from its request list, or propose your own. The file needs a line that starts with `Repository:`, a line that starts with `Feature:`, and three draft acceptance criteria, AC1 to AC3, in given, when, then form. Add the autonomy level and the review tier you expect, by your own rules.

### Check 2 min

```bash
# file: terminal
git add -A
git commit -m "Add the team's rules for agent use"
uv run ../lab.py check 4.4
```

### ✱ Stretch

For each of the five incidents, name the one rule of your document that would have prevented it, and mark that rule with the incident's number. An incident with no rule is a gap; a rule with no incident may still be right, and you should be able to say why it is there.

## Check yourself

1. Which of your rules is enforced by a tool, and which depends on people remembering?
2. What would a new developer be allowed to hand to an agent on their first day, by your rules?
3. Who reviews these rules, and when?
