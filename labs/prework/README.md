# Pre-work: code-reading drills

About two hours, before Day 1, without an assistant and without running the code first. The
opening of Day 1 ends with a ten-minute entry quiz, before session 1, with questions of the same kind; it is a
self-check and carries no marks. All of the code is from the booking service you work on during the course (`labs/kit/base/src/booking/`).

How to do a drill: write your answer on paper, then run the code to check yourself. A wrong
prediction is the useful result: find the line you misread. In the course folder, this command prints the
answer of every "predict" drill:

    uv run labs/prework/drills.py

## Set up the workspace

Do this before the drills, since it installs what they need: the first morning has no time set aside for it.
Follow the part "Before Day 1" of the Quick start in [`labs/README.md`](../README.md), until the tests print `77 passed`.
On Windows, if a tool says that a file name is too long, see the last paragraph of that page. If a step
still fails, write down the message and send it to your trainer before the course.

## Part 1: predict the output

**P1.** Amounts are halalas; 2500 basis points are 25%.

```python
def pct(amount: int, basis_points: int) -> int:
    return (amount * basis_points + 5000) // 10000

print(pct(10000, 1500), pct(333, 1500), pct(3, 5000))
```

**P2.**

```python
def sar(halalas: int) -> str:
    sign = "-" if halalas < 0 else ""
    whole, part = divmod(abs(halalas), 100)
    return f"{sign}{whole}.{part:02d}"

print(sar(12550), sar(5), sar(-1200))
```

**P3.** `Slot(start, end)` holds two datetimes on the same day.

```python
def overlaps(a, b) -> bool:
    return a.start < b.end and b.start < a.end

# a is 9 to 11, b is 10 to 12, c is 11 to 12 (hours of one day)
print(overlaps(a, b), overlaps(a, c), overlaps(b, c))
```

**P4.** What does this print, and how many times is the loop body entered?

```python
taken = [(13, 16), (9, 12)]          # start hour, end hour
cursor, close, free = 8, 20, []
for start, end in sorted(taken):
    if start > cursor:
        free.append((cursor, start))
    cursor = max(cursor, end)
if cursor < close:
    free.append((cursor, close))
print(free)
```

**P5.**

```python
def deposit_for(total: int) -> int:
    return min(total, max(10000, (total * 2000 + 5000) // 10000))

print(deposit_for(138000), deposit_for(20000), deposit_for(6900))
```

**P6.** One of these raises an exception. Which, and which exception?

```python
values = {"BOOKING_PORT": "8080"}
print(int(values.get("BOOKING_PORT", "9000")))
print(values.get("BOOKING_DB", "booking.sqlite"))
print(int(values.get("BOOKING_STAFF_KEY", "")))
```

## Part 2: Parsons problems

The lines of a correct function, shuffled. Put them in order and give each its indentation.
One line in each problem is a distractor that does not belong.

**S1.** `refund_for`: all of the deposit with 72 hours of notice or more, half with 24 hours
or more, nothing after that; a government body always gets all of it.

```python
return 0
if notice >= timedelta(hours=24):
def refund_for(deposit, is_government, notice):
return deposit // 2
if notice >= timedelta(hours=72):
return deposit
if is_government:
return deposit
if notice > timedelta(hours=72):
```

**S2.** `minutes_in_window`: how many minutes of a slot fall inside a daily window.

```python
return 0
end = min(slot_end, window_end)
def minutes_in_window(slot_start, slot_end, window_start, window_end):
start = max(slot_start, window_start)
return int((end - start).total_seconds() // 60)
if end <= start:
start = min(slot_start, window_start)
```

**S3.** A test: a second booking of a slot that is already taken is refused.

```python
with pytest.raises(Conflict):
def test_create_refuses_overlap(service):
service.create(request(venue="V-07", day=2, start=11, end=14))
assert service.create(request(venue="V-07", day=2, start=11, end=14))
```

## Part 3: read a diff

```diff
@@ def quote(venue, customer_kind, slot, attendees):
-    base = venue.hourly_rate * slot.minutes // 60
+    hours = slot.minutes // 60
+    base = venue.hourly_rate * hours
```

**D1.** The commit message says "Refactor: no change in behaviour". For which bookings is that
true, and for which is it false? Give one booking length for each.

The answers are with your trainer and in `labs/solutions/prework_answers.md`.
