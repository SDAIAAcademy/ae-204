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

Use three of the predict drills with changed numbers, one Parsons problem and D1 with another
length. Ten minutes, on paper. It is a self-check: participants compare their own answers, and it
carries no marks.
