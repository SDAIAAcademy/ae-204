# Specification: move a booking to another time

Request: requests/reschedule.md (the product owner). Status: agreed with the product owner.

## What changes

A customer can move a booking to another slot of the same venue with one request,
`POST /bookings/<id>/reschedule` with `start` and `end`. The booking keeps its id.

## Acceptance criteria

### AC1: a valid move
- Given a pending or confirmed booking that starts 24 hours or more from now
- When the customer asks for a free slot of the same venue that passes every booking rule
- Then the booking keeps its id and its status, holds the new start and end, and the audit
  trail has a `rescheduled` entry with the old and the new start

### AC2: a taken slot
- Given another active booking of the venue overlaps the requested slot
- When the customer asks for the move
- Then the answer is 409 `slot_taken` and the booking is unchanged
- And the booking's own current slot does not count as taken

### AC3: too late
- Given the booking starts less than 24 hours from now
- When the customer asks for any move
- Then the answer is 422 `reschedule_too_late` and the booking is unchanged

### AC4: at most two moves
- Given the booking was already moved twice
- When the customer asks for a third move
- Then the answer is 422 `reschedule_limit`

### AC5: the price follows the new slot
- Given a booking with a total and a deposit
- When it is moved to a slot with a different price (a weekend day, the peak hours)
- Then the total and the deposit are those of the new slot, and the answer reports
  `difference_sar`, the new total minus the old one

## Out of scope

- Moving to another venue, or changing the number of attendees
- Collecting or returning the price difference (the payment team owns that)
- A notice to the customer

## Open questions (answered)

- A cancelled booking cannot be moved: 422 `not_active`. (Product owner: yes.)
- The 24 hours count from the current start, not the new one. (Product owner: yes.)
