---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
lab: "1.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D1_3_turn_product_owner.html"
---

# Lab 1.3 · A specification with five acceptance criteria

Turn a product owner's feature request into a specification with five acceptance criteria.

Day 1 · Session 3: From request to specification

### Goal

Turn a request written by the product owner of Hajz, into a specification with five acceptance criteria that a test, a reviewer or an agent can check.

## What you need

- The workspace (`hajz-labs/hajz`)
- AI policy: write the first version yourself. An assistant may criticise it afterwards (the stretch); it does not write it

### Read the request; list what cannot be checked 5 min

```bash
# file: terminal
uv run ../lab.py start 1.3
cat requests/reschedule.md
```

Underline every phrase nobody could test as written ("quickly and easily", "fair about the price", "not open to abuse", "last-minute"). For each one, write the question you would ask the product owner. Your trainer plays her: ask.

### Write five criteria as given, when, then 12 min

Create `specs/reschedule.md`. Each criterion has a heading `### AC1: ...` and three parts. State limits as numbers and answers as the status and error code a caller sees.

```markdown
<!-- file: specs/reschedule.md -->
### AC3: too late
- Given the booking starts less than 24 hours from now
- When the customer asks for any move
- Then the answer is 422 `reschedule_too_late` and the booking is unchanged
```

Cover the success case, a taken slot, the two limits against abuse, and the price. Read `docs/tariff.md` and `src/hajz/policy.py` for the rules that already exist; do not invent a rule that contradicts them.

### Add out of scope and open questions 5 min

Two more sections: `## Out of scope` (what this change does not do, so nobody builds it by accident) and `## Open questions` (what the product owner has not decided, each with her answer once you have it).

### Check and commit 3 min

```bash
# file: terminal
uv run ../lab.py check 1.3
git add -A
git commit -m "Specify moving a booking"
```

The check looks at the form: five criteria, three parts each, no word that cannot be checked, limits as numbers. Whether the criteria are the right ones is for your trainer and for the product owner.

### ✱ Stretch

Now an assistant may help, as a critic. Give it your specification and ask the question below. Add what it finds to your open questions.

Prompt for Chat assistant:

```text
Here is a specification with five acceptance criteria. Do not rewrite it. List the behaviours a developer would have to guess because no criterion decides them: paste specs/reschedule.md
```

## Check yourself

1. Could two developers read each criterion and write the same test?
2. Which sentence of the request became a number, and who chose the number?
3. What happens to a cancelled booking that somebody tries to move? Does your specification say?
