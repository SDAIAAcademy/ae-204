# Plan: move a booking to another time

Specification: specs/reschedule.md. One step at a time; stop for review after each step.

## Step 1: the rule
- Change: `check_reschedule(booking, times_moved, now)` in the policy module raises
  `not_active`, `reschedule_too_late` or `reschedule_limit`. Tests for each side of each limit.
- Files: src/hajz/policy.py, tests/test_policy.py
- Covers: AC3, AC4
- Check: `uv run pytest tests/test_policy.py -k reschedule`

## Step 2: the service
- Change: `BookingService.reschedule(booking_id, start, end)` checks the rule and the booking
  rules, ignores the booking's own slot, reprices, stores and audits. `Store.move_booking`
  and `Store.times_moved`; the audit action `rescheduled`.
- Files: src/hajz/service.py, src/hajz/store.py, src/hajz/audit.py, tests/test_service.py
- Covers: AC1, AC2, AC4, AC5
- Check: `uv run pytest tests/test_service.py -k reschedule`

## Step 3: the route
- Change: `POST /bookings/<id>/reschedule` with `start` and `end`; the answer carries
  `difference_sar`. A malformed body is 400 `invalid`.
- Files: src/hajz/api.py, src/hajz/validation.py, tests/test_api.py
- Covers: AC1, AC5
- Check: `uv run pytest tests/test_api.py -k reschedule`

## Step 4: the gates and the note
- Change: one paragraph in docs/architecture.md. No code.
- Files: docs/architecture.md
- Covers: AC1
- Check: `uv run pytest && uv run ruff check . && uv run mypy`
