---
course: "Software Engineering with Coding Agents"
code: "AE-204"
version: "2027.1.0"
lab: "3.2"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D3_2_add_property_tests.html"
---

# Lab 3.2 · Properties and mutants on the pricing rule

Add property tests to the pricing rule and run mutation testing to find untested behaviour.

Day 3 · Session 2: Property-based and mutation testing

### Goal

An agent added a discount for long bookings to the pricing rule and wrote two example tests; everything is green. Add property tests, run mutation testing before and after, and report what the original tests missed.

## What you need

- The workspace; the lab starts from `start/3.2`: the agent's change is the last commit, and the product owner's request is `requests/long-bookings.md`
- Hypothesis, already a development dependency, and the mutation tool of the repository, `tools/mutate.py`
- AI policy: tutor. Your first properties are your own. No agent runs in this lab

### Run mutation testing on the agent's tests 4 min

```bash
# file: terminal
uv run ../lab.py start 3.2
cat requests/long-bookings.md
git show --stat HEAD
uv run pytest tests/test_pricing.py
uv run python tools/mutate.py src/hajz/pricing.py --tests tests/test_pricing.py
```

The tool changes one small thing in `pricing.py` at a time (a number, a comparison, an operator) and runs the tests. A mutant that no test notices has survived. Write down the score and read the list of survivors: each line is a behaviour no test checks.

### Write three properties; read the failing case 9 min

Create `tests/test_pricing_properties.py`. A property is a statement that holds for every booking; Hypothesis looks for a booking that breaks it. Take the statements from the request and the tariff, not from the code.

```python
# file: tests/test_pricing_properties.py
from datetime import datetime, timedelta
from hypothesis import given, strategies as st
from hajz import seed
from hajz.models import CustomerKind
from hajz.pricing import quote
from hajz.timeslots import Slot

venues = st.sampled_from(seed.VENUES)
kinds = st.sampled_from(list(CustomerKind))

@st.composite
def slots(draw):
    day = draw(st.integers(min_value=2, max_value=28))
    start = draw(st.integers(min_value=12, max_value=44))  # half hours
    length = draw(st.integers(min_value=1, max_value=46 - start))
    begin = datetime(2026, 11, day) + timedelta(minutes=30 * start)
    return Slot(begin, begin + timedelta(minutes=30 * length))

@given(venues, kinds, slots(), st.integers(min_value=1, max_value=500))
def test_no_price_is_negative(venue, kind, when, people):
    assert quote(venue, kind, when, people).total >= 0
```

Add two more: a government body pays the cleaning fee and nothing else; a charity never pays more than a company for the same booking. Run the file. Hypothesis prints the smallest booking it found that breaks a property: read who books, for how long, and what the total is.

```bash
# file: terminal
uv run pytest tests/test_pricing_properties.py
```

### Fix the defect; add boundary examples 6 min

Read the line of `quote` that adds the two discounts, and the request again: the long-booking discount applies to what the customer pays after their own discount. Fix that line by hand. Then add an example test on each side of a limit the survivors pointed at: six hours exactly and just under; the end of the peak window; 100 and 101 attendees.

```bash
# file: terminal
uv run pytest
```

### Run mutation testing again; write the report 6 min

```bash
# file: terminal
uv run python tools/mutate.py src/hajz/pricing.py --tests tests/test_pricing.py tests/test_pricing_properties.py
```

Write `reports/3.2-mutation.md`: one line that starts with **Before** and one that starts with **After**, each with its score as a percentage; what the original tests missed; and for every mutant that still survives, its number (as `#20`) and why you leave it. Then commit and check.

```bash
# file: terminal
git add -A
git commit -m "Test the long-booking discount with properties"
uv run ../lab.py check 3.2
```

### ✱ Stretch

Write the property "a longer booking never costs less" for the same venue, customer and start. It fails, and the code is doing what the request says. Decide who should see the result, and put one sentence for that person in your report.

## Check yourself

1. The agent's two tests passed and covered the new lines. Why did they not find the defect?
2. Where did each of your properties come from: the code, the request or the tariff?
3. What is the difference between a surviving mutant you kill and one you explain?
