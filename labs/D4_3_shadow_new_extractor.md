---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.7.0"
lab: "4.3"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D4_3_shadow_new_extractor.html"
---

# Lab 4.3 · Shadow the new extractor behind the facade

Route booking requests through a facade, run the model-backed extractor in shadow beside the legacy parser, keep every input with both outputs, and move one slice on measured agreement.

Day 4 · Session 3: Migrating behind a facade

### Goal

Every caller of the booking service depends on a legacy parser written for the English web form. Move request parsing to the model path without a switch-over day: keep one address for callers, run the new path in shadow, keep every input with both outputs, measure agreement by field and by language, and move one small slice with a written rule for moving it back.

## What you need

- The workspace; the lab starts from `start/4.3`: the booking assistant with the facade in `src/booking/assist/facade.py`, the legacy parser in `legacy.py`, and the `comparisons` table in `store.py`
- `tools/measure.py 4.3` sends 120 booking requests, 78 in English and 42 in Arabic, through the facade, with the stand-in as the hosted model
- AI policy: full. An agent may write the shadow; the decision and its rule are yours

### Route every request through the facade 4 min

```bash
# file: terminal
uv run ../lab.py start 4.3
uv run python tools/measure.py 4.3
```

Read `Facade.handle`: callers have one entry point, and `ROUTING` gives each language the share the new path serves. Today every request goes to the legacy parser and nothing is kept. Read `legacy.parse` too: which fields can it read in an Arabic request?

### Run the new path in shadow; keep both outputs 7 min

Change `handle` so that, with `SHADOW = True`, the path that does not serve runs as well, and one row goes into `comparisons` per request: the text, the language, the legacy output, the new output and which path served. Use `self.store.execute` with an `INSERT`.

The shadow must never change the caller's answer: if the model fails while the legacy parser is serving, catch the model's error, keep it in the row, and answer as before.

```bash
# file: terminal
uv run python tools/measure.py 4.3
```

Every request should now leave one comparison.

### Calculate agreement by field and by language 6 min

```bash
# file: terminal
uv run python tools/measure.py 4.3 --disagreements en
uv run python tools/measure.py 4.3 --disagreements ar
```

Read the agreement table, then the disagreements of each language. For each English one, which path is wrong? For the Arabic ones? Then work out one overall figure for all 120 requests on all six fields, and say what it hides.

### Move one slice and write the decision 5 min

Set a small share for one language in `ROUTING`, keep the shadow on, and measure again: the routing lines show how many requests the new path now serves.

Create `notes/4.3-migration.md`: the agreement by language as percentages, what the disagreements are, the slice you moved and why that one, and a line that starts "Roll back:" and says when you would set the share back to 0, as a measure and a threshold. Add one sentence on what the other language needs instead of agreement.

### Check and commit 3 min

```bash
# file: terminal
uv run pytest
git add -A
git commit -m "Facade: shadow the model path, keep comparisons, move one slice"
uv run ../lab.py check 4.3
```

### ✱ Stretch

Write the condition, in agreement and in volume, under which the legacy parser can be switched off. Name the measure, the threshold, how much traffic and for how long, and who looks at the rows the condition does not cover.

## Check yourself

1. The overall agreement is under 60%. Why is that not a reason to stop the migration?
2. For Arabic, which path does the disagreement blame, and how do you know without trusting either?
3. What would a caller see if the shadow let the model's error through while the model was down?
