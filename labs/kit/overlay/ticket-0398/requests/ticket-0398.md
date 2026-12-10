# Ticket 0398: a free hour between two bookings cannot be booked

Reported by Bina Training Centre (C-06).

Meeting Room Najd (V-07) is booked on Monday 2 November 2026 for two interview blocks, with
one free hour between them at midday. The availability page shows that hour as free. A
request for exactly that hour is refused with "V-07 is taken".

The maintainer added a test that fails: `test_back_to_back_booking_is_accepted` in tests/test_api.py.
