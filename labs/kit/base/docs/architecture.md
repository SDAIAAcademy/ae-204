# How a request travels

    server.py  ->  api.py  ->  validation.py  ->  service.py  ->  policy.py
                                                       |      ->  timeslots.py
                                                       |      ->  pricing.py
                                                       |      ->  store.py  (SQLite)
                                                       |      ->  audit.py
                                    api.py  ->  notices.py  (the text for the customer)

- `api.py` knows HTTP shapes and nothing about rules.
- `service.py` is the only module that changes a booking.
- `policy.py`, `pricing.py` and `timeslots.py` are pure: no clock, no database.
- `store.py` is the only module that writes SQL.

Staff routes (`/bookings/<id>/confirm`, `/reports/utilisation`) need the staff key in the
`X-Api-Key` header. The key is read from the environment (`BOOKING_STAFF_KEY`).
