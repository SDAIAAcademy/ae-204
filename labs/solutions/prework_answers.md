# Pre-work: answers

The "predict" answers are printed by `uv run labs/prework/drills.py`.

## Part 1

- **P1.** `1500 50 2`. 49.95 rounds up to 50; 1.5 rounds up to 2: half up, by adding 5000 before the division.
- **P2.** `125.50 0.05 -12.00`. `divmod(5, 100)` is `(0, 5)`, and `:02d` pads the 5.
- **P3.** `True False True`. Slots are half-open: a slot that ends at 11 and one that starts at 11 share no minute.
- **P4.** `[(8, 9), (12, 13), (16, 20)]`; the loop body is entered twice. `sorted` puts (9, 12) first.
- **P5.** `27600 10000 6900`. A fifth of the total; at least 10000; never more than the total.
- **P6.** The third line raises `ValueError`: `int("")`. The key is missing, so the default, an empty text, is converted.

## Part 2

**S1.** The distractor is `if notice > timedelta(hours=72):` (with `>`, exactly 72 hours would get half).

```python
def refund_for(deposit, is_government, notice):
    if is_government:
        return deposit
    if notice >= timedelta(hours=72):
        return deposit
    if notice >= timedelta(hours=24):
        return deposit // 2
    return 0
```

**S2.** The distractor is `start = min(slot_start, window_start)` (the overlap starts at the later of the two starts).

```python
def minutes_in_window(slot_start, slot_end, window_start, window_end):
    start = max(slot_start, window_start)
    end = min(slot_end, window_end)
    if end <= start:
        return 0
    return int((end - start).total_seconds() // 60)
```

**S3.** The distractor is the line with `assert`: the call must raise, so nothing is returned to assert on.

```python
def test_create_refuses_overlap(service):
    with pytest.raises(Conflict):
        service.create(request(venue="V-07", day=2, start=11, end=14))
```

## Part 3

**D1.** True for whole hours (120 minutes: 2 hours either way). False for any length with a
half hour: 90 minutes gives `hours = 1`, so an hour and a half is charged as one hour. The old
line multiplied first and divided after. This is the regression of lab 4.4.

## Entry quiz

Five questions, ten minutes, on paper, at the end of the opening of Day 1, before session 1: three of
the predict drills with changed numbers, one Parsons problem and D1 with another length. Seven minutes
to write, three to compare and recall. Copy the questions only, up to "Answers to the entry quiz".
It is a self-check: participants compare their own answers, and it carries no marks.

**Q1.** What does this print?

```python
def pct(amount: int, basis_points: int) -> int:
    return (amount * basis_points + 5000) // 10000

print(pct(20000, 1500), pct(333, 1000), pct(5, 5000))
```

**Q2.** What does this print, and how many times is the loop body entered?

```python
taken = [(15, 18), (8, 10)]          # start hour, end hour
cursor, close, free = 8, 20, []
for start, end in sorted(taken):
    if start > cursor:
        free.append((cursor, start))
    cursor = max(cursor, end)
if cursor < close:
    free.append((cursor, close))
print(free)
```

**Q3.** What does this print?

```python
def deposit_for(total: int) -> int:
    return min(total, max(10000, (total * 2000 + 5000) // 10000))

print(deposit_for(90000), deposit_for(8000), deposit_for(40000))
```

**Q4.** Put the lines in order and give each its indentation. One line does not belong. The rule here
is: all of the deposit with 48 hours of notice or more, half with 12 hours or more, nothing after
that; a government body always gets all of it.

```python
if notice > timedelta(hours=12):
return deposit
if is_government:
return 0
if notice >= timedelta(hours=12):
def refund_for(deposit, is_government, notice):
return deposit
if notice >= timedelta(hours=48):
return deposit // 2
```

**Q5.** The hourly rate is 20000 halalas. What does a booking of 150 minutes cost before this change,
and after it? Name one length for which the change makes no difference.

```diff
-    base = venue.hourly_rate * slot.minutes // 60
+    hours = slot.minutes // 60
+    base = venue.hourly_rate * hours
```

### Answers to the entry quiz

- **Q1.** `3000 33 3`. 33.3 rounds down to 33; 2.5 rounds up to 3.
- **Q2.** `[(10, 15), (18, 20)]`; the loop body is entered twice. `sorted` puts (8, 10) first, and it
  starts when the day opens, so there is no gap before it.
- **Q3.** `18000 8000 10000`. A fifth of the total; never more than the total; at least 10000.
- **Q4.** The distractor is `if notice > timedelta(hours=12):` (with `>`, exactly 12 hours would get
  nothing). The test for a government body may also stand after the one for 48 hours, since both
  return the whole deposit; it must stand before the one for 12 hours.

```python
def refund_for(deposit, is_government, notice):
    if is_government:
        return deposit
    if notice >= timedelta(hours=48):
        return deposit
    if notice >= timedelta(hours=12):
        return deposit // 2
    return 0
```

- **Q5.** 50000 halalas before (2.5 hours), 40000 after (2 hours): SAR 100 too little. Any whole number
  of hours makes no difference, for example 180 minutes: 60000 both times.

### What to recall before session 1

Ask for a show of hands on each question. Where hands go up, say the recall to the room in one sentence.
Nobody hands in a paper, and no score is recorded.

| Missed | Recall before session 1 | Drill to repeat | Used in session 1 |
|---|---|---|---|
| Q1 or Q3 | `//` drops the remainder, so adding 5000 first rounds half up; `max` sets a floor, `min` a ceiling | P1, P5 | predicting output |
| Q2 | Sort first, then walk from the opening hour and note each gap | P4 | the checkpoint on free slots |
| Q4 | `>=` includes the exact value, `>` does not; test the longer notice first | S1 | the failing test |
| Q5 | A minus line is the old code, a plus line the new; work out both with the same number: dividing first drops the half hour | D1 | reading a diff |

Note who missed three or more: sit with them first when the room predicts and reads a diff in session 1,
and point them to the drills in the table.
