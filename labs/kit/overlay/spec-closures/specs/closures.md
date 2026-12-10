# Specification: close a venue for maintenance

Request: the product owner, for the venue managers. Status: agreed.

## What changes

Staff can close a venue for a range of days. A closed venue takes no new bookings on those
days and shows no free slots.

## The interface

- `POST /venues/<id>/closures`, staff only (the `X-Api-Key` header), with a JSON body:
  `{"first_day": "2026-11-15", "last_day": "2026-11-17", "reason": "Floor repair"}`.
  Both days are included. The answer is 201 with `venue_id`, `first_day`, `last_day`, `reason`.
- Without the staff key the answer is 403 `forbidden`.
- A `last_day` before the `first_day`, or a day that is not an ISO date, is 400 `invalid`.

## Acceptance criteria

### AC1: a closed day takes no booking
- Given V-05 is closed from 2026-11-15 to 2026-11-17
- When a customer asks for a booking of V-05 on 2026-11-16
- Then the answer is 422 `venue_closed`

### AC2: a closed day shows no free slot
- Given the same closure
- When anyone asks for the availability of V-05 on 2026-11-15
- Then `free` is an empty list

### AC3: the days around the closure are open
- Given the same closure
- When a customer asks for a booking of V-05 on 2026-11-18, or of V-04 on 2026-11-16
- Then the booking is created (201)

### AC4: only staff close a venue
- Given no staff key in the request
- When somebody posts a closure
- Then the answer is 403 and the venue stays open

## Out of scope

- Bookings that already exist on a closed day (the venue manager calls those customers)
- Removing or changing a closure
