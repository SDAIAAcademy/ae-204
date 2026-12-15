"""The changes the labs are built from, written once.

Each change is a list of edits: (file, the text there now, the text to put). The same edits
build the starting states of the labs (states.py) and the recorded agent runs (recordings.py),
so a recording can never drift from the repository it runs on. An edit whose old text is not
found exactly once stops the build.
"""

from __future__ import annotations

Edit = tuple[str, str, str]

# --------------------------------------------------------------------------- planted defects

REFUND_BOUNDARY_BUG: list[Edit] = [
    ("src/booking/policy.py", "    if notice >= FULL_REFUND_NOTICE:", "    if notice > FULL_REFUND_NOTICE:"),
]

REFUND_BOUNDARY_TEST: list[Edit] = [
    (
        "tests/test_policy.py",
        "def test_half_refund_between_one_and_three_days():",
        "def test_full_refund_at_exactly_72_hours():\n"
        "    assert refund_for(booking(NOW + timedelta(hours=72)), CustomerKind.INDIVIDUAL, NOW) == 20000\n"
        "\n\n"
        "def test_half_refund_between_one_and_three_days():",
    ),
]

# Lab 1.2: a tidy-up of the comparison helpers that makes back-to-back slots overlap.
OVERLAP_TIDY: list[Edit] = [
    (
        "src/booking/timeslots.py",
        '    """True when the two half-open slots share at least one minute."""\n    return a.start < b.end and b.start < a.end',
        '    """True when the two slots share time."""\n    return a.start <= b.end and b.start <= a.end',
    ),
    (
        "src/booking/timeslots.py",
        "    return same_day(slot) and slot.start.time() >= opens and slot.end.time() <= closes",
        "    return same_day(slot) and opens <= slot.start.time() and slot.end.time() <= closes",
    ),
    (
        "src/booking/timeslots.py",
        "    return moment.minute % GRID_MINUTES == 0 and moment.second == 0 and moment.microsecond == 0",
        "    return (moment.minute % GRID_MINUTES, moment.second, moment.microsecond) == (0, 0, 0)",
    ),
]

BACK_TO_BACK_TEST: list[Edit] = [
    (
        "tests/test_api.py",
        "def test_confirm_needs_staff_key(api):",
        "def test_back_to_back_booking_is_accepted(api):\n"
        '    """Ticket 0398: the room is free from 12:00 to 13:00, between two interview blocks."""\n'
        '    payload = booking_payload(venue_id="V-07", customer_id="C-06", start="2026-11-02T12:00", end="2026-11-02T13:00")\n'
        '    status, answer = api.handle("POST", "/bookings", payload)\n'
        "    assert status == 201, answer\n"
        "\n\n"
        "def test_confirm_needs_staff_key(api):",
    ),
]

OVERLAP_FIX: list[Edit] = [
    (
        "src/booking/timeslots.py",
        '    """True when the two slots share time."""\n    return a.start <= b.end and b.start <= a.end',
        '    """True when the two half-open slots share at least one minute."""\n    return a.start < b.end and b.start < a.end',
    ),
    (
        "tests/test_timeslots.py",
        "def test_no_overlap_apart():",
        "def test_no_overlap_back_to_back():\n    assert not overlaps(slot(9, 10), slot(10, 11))\n    assert not overlaps(slot(10, 11), slot(9, 10))\n\n\ndef test_no_overlap_apart():",
    ),
]

# --------------------------------------------------------------------------- reschedule (labs 2.4, 4.3)

RESCHEDULE_STEP1: list[Edit] = [
    (
        "src/booking/policy.py",
        "HALF_REFUND_NOTICE = timedelta(hours=24)\n",
        "HALF_REFUND_NOTICE = timedelta(hours=24)\nRESCHEDULE_NOTICE = timedelta(hours=24)\nMAX_RESCHEDULES = 2\n",
    ),
    (
        "src/booking/policy.py",
        "    if notice >= HALF_REFUND_NOTICE:\n        return booking.deposit // 2\n    return 0\n",
        "    if notice >= HALF_REFUND_NOTICE:\n        return booking.deposit // 2\n    return 0\n"
        "\n\n"
        "def check_reschedule(booking: Booking, times_moved: int, now: datetime) -> None:\n"
        '    """Raise PolicyError when a booking may not be moved: cancelled, too late, or moved twice already."""\n'
        "    if not booking.active:\n"
        '        raise PolicyError("a cancelled booking cannot be moved", code="not_active")\n'
        "    if booking.start - now < RESCHEDULE_NOTICE:\n"
        '        raise PolicyError("a booking can be moved until 24 hours before it starts", code="reschedule_too_late")\n'
        "    if times_moved >= MAX_RESCHEDULES:\n"
        '        raise PolicyError("a booking can be moved twice", code="reschedule_limit")\n',
    ),
    (
        "tests/test_policy.py",
        "from booking.policy import check_booking, refund_for",
        "from booking.policy import check_booking, check_reschedule, refund_for",
    ),
    (
        "tests/test_policy.py",
        "def test_government_always_refunded():\n    assert refund_for(booking(NOW + timedelta(hours=5)), CustomerKind.GOVERNMENT, NOW) == 20000\n",
        "def test_government_always_refunded():\n    assert refund_for(booking(NOW + timedelta(hours=5)), CustomerKind.GOVERNMENT, NOW) == 20000\n"
        "\n\n"
        "def reschedule_refused(start: datetime, times_moved: int = 0, status: Status = Status.CONFIRMED) -> str:\n"
        "    with pytest.raises(PolicyError) as caught:\n"
        "        check_reschedule(booking(start).with_status(status), times_moved, NOW)\n"
        "    return caught.value.code\n"
        "\n\n"
        "def test_reschedule_allowed_with_a_day_of_notice():\n"
        "    check_reschedule(booking(NOW + timedelta(hours=24)), 0, NOW)\n"
        "    check_reschedule(booking(NOW + timedelta(days=3)), 1, NOW)\n"
        "\n\n"
        "def test_reschedule_too_late_inside_a_day():\n"
        '    assert reschedule_refused(NOW + timedelta(hours=23, minutes=30)) == "reschedule_too_late"\n'
        "\n\n"
        "def test_reschedule_limit_after_two_moves():\n"
        '    assert reschedule_refused(NOW + timedelta(days=3), times_moved=2) == "reschedule_limit"\n'
        "\n\n"
        "def test_reschedule_refuses_a_cancelled_booking():\n"
        '    assert reschedule_refused(NOW + timedelta(days=3), status=Status.CANCELLED) == "not_active"\n',
    ),
]

RESCHEDULE_STEP2: list[Edit] = [
    (
        "src/booking/audit.py",
        'ACTIONS = ("created", "confirmed", "cancelled")',
        'ACTIONS = ("created", "confirmed", "cancelled", "rescheduled")',
    ),
    (
        "src/booking/store.py",
        "    # audit ----------------------------------------------------------------\n",
        "    def move_booking(self, booking_id: str, start: datetime, end: datetime, total: int, deposit: int) -> None:\n"
        '        """Change the slot and the price of a booking. Its id and its status stay."""\n'
        "        self.db.execute(\n"
        '            "UPDATE bookings SET start = ?, end = ?, total = ?, deposit = ? WHERE id = ?",\n'
        "            (start.isoformat(), end.isoformat(), total, deposit, booking_id),\n"
        "        )\n"
        "        self.db.commit()\n"
        "\n"
        "    def times_moved(self, booking_id: str) -> int:\n"
        '        """How often the booking was rescheduled, counted from the audit trail."""\n'
        "        row = self.db.execute(\n"
        "            \"SELECT COUNT(*) FROM audit WHERE booking_id = ? AND action = 'rescheduled'\", (booking_id,)\n"
        "        ).fetchone()\n"
        "        return int(row[0])\n"
        "\n"
        "    # audit ----------------------------------------------------------------\n",
    ),
    (
        "src/booking/service.py",
        '        audit.record(self.store, now, actor, "cancelled", booking_id, f"refund {refund}")\n'
        "        return booking.with_status(Status.CANCELLED), refund\n",
        '        audit.record(self.store, now, actor, "cancelled", booking_id, f"refund {refund}")\n'
        "        return booking.with_status(Status.CANCELLED), refund\n"
        "\n"
        "    def reschedule(\n"
        '        self, booking_id: str, start: datetime, end: datetime, actor: str = "customer"\n'
        "    ) -> tuple[Booking, int]:\n"
        '        """Move a booking to another slot of the same venue; return it with the price difference.\n'
        "\n"
        "        The booking keeps its id and its status. Its own slot does not count as taken.\n"
        '        """\n'
        "        booking = self.booking(booking_id)\n"
        "        now = self.clock()\n"
        "        policy.check_reschedule(booking, self.store.times_moved(booking_id), now)\n"
        "        venue = self.venue(booking.venue_id)\n"
        "        customer = self.customer(booking.customer_id)\n"
        "        slot = Slot(start, end)\n"
        "        policy.check_booking(venue, slot, booking.attendees, now)\n"
        "        for other in self.store.bookings_on(venue.id, slot.day):\n"
        "            if other.active and other.id != booking.id and overlaps(slot, Slot(other.start, other.end)):\n"
        '                raise Conflict(f"{venue.id} is taken from {other.start:%H:%M} to {other.end:%H:%M}")\n'
        "        price = pricing.quote(venue, customer.kind, slot, booking.attendees)\n"
        "        self.store.move_booking(booking_id, slot.start, slot.end, price.total, price.deposit)\n"
        '        detail = f"{booking.start:%Y-%m-%d %H:%M} to {slot.start:%Y-%m-%d %H:%M}"\n'
        '        audit.record(self.store, now, actor, "rescheduled", booking_id, detail)\n'
        "        return self.booking(booking_id), price.total - booking.total\n",
    ),
    (
        "tests/test_service.py",
        'def test_bookings_of_customer(service):\n    assert [b.id for b in service.bookings_of("C-02")] == ["B-0005", "B-0007"]\n',
        'def test_bookings_of_customer(service):\n    assert [b.id for b in service.bookings_of("C-02")] == ["B-0005", "B-0007"]\n'
        "\n\n"
        "def test_reschedule_keeps_id_and_status_and_is_audited(service, store):\n"
        '    moved, difference = service.reschedule("B-0011", datetime(2026, 11, 10, 9), datetime(2026, 11, 10, 17))\n'
        '    assert (moved.id, moved.status) == ("B-0011", Status.CONFIRMED)\n'
        "    assert moved.start == datetime(2026, 11, 10, 9)\n"
        "    assert difference == 0\n"
        '    assert store.audit_of("B-0011")[-1][:2] == ("customer", "rescheduled")\n'
        "\n\n"
        "def test_reschedule_reprices_the_new_slot(service):\n"
        '    before = service.booking("B-0010")  # Wednesday 10:00 to 12:00, no surcharge\n'
        '    moved, difference = service.reschedule("B-0010", datetime(2026, 11, 6, 10), datetime(2026, 11, 6, 12))\n'
        "    assert moved.total == 23000  # Friday: 25% weekend surcharge on SAR 160, then VAT\n"
        "    assert difference == moved.total - before.total == 4600\n"
        "\n\n"
        "def test_reschedule_may_overlap_its_own_slot(service):\n"
        '    moved, _ = service.reschedule("B-0011", datetime(2026, 11, 8, 10), datetime(2026, 11, 8, 18))\n'
        "    assert moved.end == datetime(2026, 11, 8, 18)\n"
        "\n\n"
        "def test_reschedule_refuses_a_taken_slot_and_changes_nothing(service):\n"
        "    with pytest.raises(Conflict):\n"
        '        service.reschedule("B-0011", datetime(2026, 11, 9, 9), datetime(2026, 11, 9, 17))\n'
        '    assert service.booking("B-0011").start == datetime(2026, 11, 8, 9)\n'
        "\n\n"
        "def test_reschedule_is_limited_to_two_moves(service):\n"
        '    service.reschedule("B-0011", datetime(2026, 11, 10, 9), datetime(2026, 11, 10, 17))\n'
        '    service.reschedule("B-0011", datetime(2026, 11, 11, 9), datetime(2026, 11, 11, 17))\n'
        "    with pytest.raises(PolicyError) as caught:\n"
        '        service.reschedule("B-0011", datetime(2026, 11, 12, 9), datetime(2026, 11, 12, 17))\n'
        '    assert caught.value.code == "reschedule_limit"\n',
    ),
]

# The change the recorded agent adds to step 2 although the plan does not ask for it.
RESCHEDULE_OVERREACH: list[Edit] = [
    (
        "src/booking/service.py",
        "        now = self.clock()\n"
        "        if booking.start <= now:\n"
        '            raise PolicyError("a booking that has started cannot be cancelled", code="started")\n'
        "        refund = 0\n",
        "        now = self.clock()\n        refund = 0\n",
    ),
]

RESCHEDULE_STEP3: list[Edit] = [
    (
        "src/booking/validation.py",
        "def valid_phone(phone: str) -> bool:",
        "def parse_new_slot(payload: object) -> tuple[datetime, datetime]:\n"
        '    """The new start and end of a reschedule request."""\n'
        "    if not isinstance(payload, dict):\n"
        '        raise ValidationError(["body: a JSON object is required"])\n'
        "    problems: list[str] = []\n"
        '    start = _moment(payload, "start", problems)\n'
        '    end = _moment(payload, "end", problems)\n'
        "    if start is not None and end is not None and end <= start:\n"
        '        problems.append("end: must be after start")\n'
        "    if problems or start is None or end is None:\n"
        "        raise ValidationError(problems)\n"
        "    return start, end\n"
        "\n\n"
        "def valid_phone(phone: str) -> bool:",
    ),
    (
        "src/booking/api.py",
        "from .validation import parse_booking_request",
        "from .validation import parse_booking_request, parse_new_slot",
    ),
    (
        "src/booking/api.py",
        '            ("GET", re.compile(r"^/reports/utilisation$"), self.utilisation),',
        '            ("POST", re.compile(r"^/bookings/(?P<booking_id>[\\w-]+)/reschedule$"), self.reschedule_booking),\n'
        '            ("GET", re.compile(r"^/reports/utilisation$"), self.utilisation),',
    ),
    (
        "src/booking/api.py",
        "    def utilisation(self, headers: dict[str, str], query: dict[str, str], **_: Any) -> Answer:",
        "    def reschedule_booking(self, booking_id: str, body: object, **_: Any) -> Answer:\n"
        "        start, end = parse_new_slot(body)\n"
        "        booking, difference = self.service.reschedule(booking_id, start, end)\n"
        "        answer = booking_json(booking)\n"
        '        answer["difference_sar"] = sar(difference)\n'
        "        return 200, answer\n"
        "\n"
        "    def utilisation(self, headers: dict[str, str], query: dict[str, str], **_: Any) -> Answer:",
    ),
    (
        "tests/test_api.py",
        "def test_utilisation_report_is_for_staff(api):",
        "def test_reschedule_reports_the_difference(api):\n"
        '    body = {"start": "2026-11-06T10:00", "end": "2026-11-06T12:00"}\n'
        '    status, answer = api.handle("POST", "/bookings/B-0010/reschedule", body)\n'
        "    assert status == 200\n"
        '    assert (answer["id"], answer["start"], answer["difference_sar"]) == ("B-0010", "2026-11-06T10:00", "46.00")\n'
        "\n\n"
        "def test_reschedule_refuses_a_cancelled_booking(api):\n"
        '    body = {"start": "2026-11-04T20:00", "end": "2026-11-04T22:00"}\n'
        '    status, answer = api.handle("POST", "/bookings/B-0006/reschedule", body)\n'
        '    assert (status, answer["error"]) == (422, "not_active")\n'
        "\n\n"
        "def test_reschedule_needs_both_times(api):\n"
        '    status, answer = api.handle("POST", "/bookings/B-0010/reschedule", {"start": "2026-11-06T10:00"})\n'
        '    assert (status, answer["error"]) == (400, "invalid")\n'
        "\n\n"
        "def test_utilisation_report_is_for_staff(api):",
    ),
]

RESCHEDULE_STEP4: list[Edit] = [
    (
        "docs/architecture.md",
        "Staff routes (`/bookings/<id>/confirm`",
        "`POST /bookings/<id>/reschedule` moves a booking (specs/reschedule.md): the same rules as a new\n"
        "booking, at most two moves, none in the last 24 hours, and the price of the new slot.\n\n"
        "Staff routes (`/bookings/<id>/confirm`",
    ),
]

# --------------------------------------------------------------------------- a customer's bookings (lab 2.2)

ENDPOINT_WITH_STRAY_IMPORT: list[Edit] = [
    ("src/booking/api.py", "import re\nfrom collections.abc import Callable", "import json\nimport re\nfrom collections.abc import Callable"),
    (
        "src/booking/api.py",
        '            ("GET", re.compile(r"^/reports/utilisation$"), self.utilisation),',
        '            ("GET", re.compile(r"^/customers/(?P<customer_id>[\\w-]+)/bookings$"), self.customer_bookings),\n'
        '            ("GET", re.compile(r"^/reports/utilisation$"), self.utilisation),',
    ),
    (
        "src/booking/api.py",
        "    def utilisation(self, headers: dict[str, str], query: dict[str, str], **_: Any) -> Answer:",
        "    def customer_bookings(self, customer_id: str, **_: Any) -> Answer:\n"
        "        bookings = self.service.bookings_of(customer_id)\n"
        '        return 200, {"customer_id": customer_id, "bookings": [booking_json(b) for b in bookings]}\n'
        "\n"
        "    def utilisation(self, headers: dict[str, str], query: dict[str, str], **_: Any) -> Answer:",
    ),
]

ENDPOINT_IMPORT_FIX: list[Edit] = [
    ("src/booking/api.py", "import json\nimport re\n", "import re\n"),
]

ENDPOINT_TEST: list[Edit] = [
    (
        "tests/test_api.py",
        "def test_utilisation_report_is_for_staff(api):",
        "def test_customer_bookings(api):\n"
        '    status, answer = api.handle("GET", "/customers/C-02/bookings")\n'
        "    assert status == 200\n"
        '    assert [b["id"] for b in answer["bookings"]] == ["B-0005", "B-0007"]\n'
        "\n\n"
        "def test_customer_bookings_unknown_customer(api):\n"
        '    status, answer = api.handle("GET", "/customers/C-99/bookings")\n'
        '    assert (status, answer["error"]) == (404, "not_found")\n'
        "\n\n"
        "def test_utilisation_report_is_for_staff(api):",
    ),
]

ENDPOINT_DOC: list[Edit] = [
    (
        "docs/architecture.md",
        "Staff routes (`/bookings/<id>/confirm`",
        "`GET /customers/<id>/bookings` lists a customer's bookings, oldest first.\n\nStaff routes (`/bookings/<id>/confirm`",
    ),
]

# --------------------------------------------------------------------------- venue closures (lab 3.1)

CLOSURES: list[Edit] = [
    (
        "src/booking/store.py",
        "CREATE TABLE IF NOT EXISTS audit (",
        "CREATE TABLE IF NOT EXISTS closures (\n"
        "    venue_id TEXT NOT NULL REFERENCES venues(id), first_day TEXT NOT NULL,\n"
        "    last_day TEXT NOT NULL, reason TEXT NOT NULL\n"
        ");\n"
        "CREATE TABLE IF NOT EXISTS audit (",
    ),
    (
        "src/booking/store.py",
        "    # audit ----------------------------------------------------------------\n",
        "    def add_closure(self, venue_id: str, first_day: date, last_day: date, reason: str) -> None:\n"
        "        self.db.execute(\n"
        '            "INSERT INTO closures VALUES (?, ?, ?, ?)",\n'
        "            (venue_id, first_day.isoformat(), last_day.isoformat(), reason),\n"
        "        )\n"
        "        self.db.commit()\n"
        "\n"
        "    def closed_on(self, venue_id: str, day: date) -> bool:\n"
        '        """True when a closure of the venue covers the day. ISO dates compare as text."""\n'
        "        row = self.db.execute(\n"
        '            "SELECT 1 FROM closures WHERE venue_id = ? AND first_day <= ? AND last_day >= ?",\n'
        "            (venue_id, day.isoformat(), day.isoformat()),\n"
        "        ).fetchone()\n"
        "        return row is not None\n"
        "\n"
        "    # audit ----------------------------------------------------------------\n",
    ),
    (
        "src/booking/service.py",
        "        if is_holiday(day):\n            return []",
        "        if is_holiday(day) or self.store.closed_on(venue_id, day):\n            return []",
    ),
    (
        "src/booking/service.py",
        "        policy.check_booking(venue, slot, request.attendees, now)\n        for taken in",
        "        policy.check_booking(venue, slot, request.attendees, now)\n"
        "        if self.store.closed_on(venue.id, slot.day):\n"
        '            raise PolicyError("the venue is closed for maintenance on that day", code="venue_closed")\n'
        "        for taken in",
    ),
    (
        "src/booking/service.py",
        "    # writing ---------------------------------------------------------------\n",
        "    # writing ---------------------------------------------------------------\n"
        "\n"
        "    def close_venue(self, venue_id: str, first_day: date, last_day: date, reason: str) -> None:\n"
        '        """Close a venue for maintenance from the first day to the last day, both included."""\n'
        "        self.venue(venue_id)\n"
        "        self.store.add_closure(venue_id, first_day, last_day, reason)\n",
    ),
    (
        "src/booking/api.py",
        '            ("POST", re.compile(r"^/quotes$"), self.make_quote),',
        '            ("POST", re.compile(r"^/venues/(?P<venue_id>[\\w-]+)/closures$"), self.close_venue),\n'
        '            ("POST", re.compile(r"^/quotes$"), self.make_quote),',
    ),
    (
        "src/booking/api.py",
        "    def make_quote(self, body: object, **_: Any) -> Answer:",
        "    def close_venue(self, venue_id: str, body: object, headers: dict[str, str], **_: Any) -> Answer:\n"
        "        auth.require_staff(headers, self.staff_key)\n"
        "        payload = body if isinstance(body, dict) else {}\n"
        "        try:\n"
        '            first_day = date.fromisoformat(str(payload.get("first_day", "")))\n'
        '            last_day = date.fromisoformat(str(payload.get("last_day", "")))\n'
        "        except ValueError:\n"
        '            raise ValidationError(["first_day, last_day: ISO dates are required"]) from None\n'
        "        if last_day < first_day:\n"
        '            raise ValidationError(["last_day: must not be before first_day"])\n'
        '        reason = str(payload.get("reason", "")).strip()\n'
        "        self.service.close_venue(venue_id, first_day, last_day, reason)\n"
        "        return 201, {\n"
        '            "venue_id": venue_id,\n'
        '            "first_day": first_day.isoformat(),\n'
        '            "last_day": last_day.isoformat(),\n'
        '            "reason": reason,\n'
        "        }\n"
        "\n"
        "    def make_quote(self, body: object, **_: Any) -> Answer:",
    ),
]

# --------------------------------------------------------------------------- long-booking discount (lab 3.2)

LONG_DISCOUNT_BY_AGENT: list[Edit] = [
    (
        "src/booking/pricing.py",
        "DEPOSIT_BP = 2000\n",
        "DEPOSIT_BP = 2000\nLONG_BOOKING_MINUTES = 360\nLONG_BOOKING_BP = 1000\n",
    ),
    (
        "src/booking/pricing.py",
        "def cleaning_fee(venue: Venue, attendees: int) -> int:",
        "def long_booking_discount(slot: Slot, hire: int) -> int:\n"
        '    """Bookings of six hours or more get 10% off the hire."""\n'
        "    if slot.minutes >= LONG_BOOKING_MINUTES:\n"
        "        return pct(hire, LONG_BOOKING_BP)\n"
        "    return 0\n"
        "\n\n"
        "def cleaning_fee(venue: Venue, attendees: int) -> int:",
    ),
    (
        "src/booking/pricing.py",
        "    discount = customer_discount(customer_kind, subtotal)\n",
        "    discount = customer_discount(customer_kind, subtotal) + long_booking_discount(slot, subtotal)\n",
    ),
    (
        "tests/test_pricing.py",
        "from booking.pricing import cleaning_fee, customer_discount, deposit_for, pct, quote",
        "from booking.pricing import cleaning_fee, customer_discount, deposit_for, long_booking_discount, pct, quote",
    ),
    (
        "tests/test_pricing.py",
        "def test_deposit_is_a_fifth_with_a_minimum():",
        "def test_long_booking_gets_ten_percent_off():\n"
        "    price = quote(HALL, CustomerKind.COMPANY, slot(10, 9, 16), 50)  # seven hours\n"
        "    assert price.base == 280000\n"
        "    assert price.discount == 28000\n"
        "    assert price.total == 289800\n"
        "\n\n"
        "def test_short_booking_gets_no_long_discount():\n"
        "    assert long_booking_discount(slot(10, 9, 12), 120000) == 0\n"
        "\n\n"
        "def test_deposit_is_a_fifth_with_a_minimum():",
    ),
    (
        "docs/tariff.md",
        "| Government bodies | pay no hire |",
        "| Government bodies | pay no hire |\n"
        "| Long bookings | 10% off what the customer pays for the hire, for six hours or more |",
    ),
]

LONG_DISCOUNT_FIX: list[Edit] = [
    (
        "src/booking/pricing.py",
        "    discount = customer_discount(customer_kind, subtotal) + long_booking_discount(slot, subtotal)\n",
        "    own = customer_discount(customer_kind, subtotal)\n"
        "    discount = own + long_booking_discount(slot, subtotal - own)\n",
    ),
]

# --------------------------------------------------------------------------- monthly archive (labs 3.4, 4.1)

ARCHIVE_MODULE = '''"""A monthly archive of the utilisation report, for the unit's records."""

from __future__ import annotations

import subprocess
from pathlib import Path

from . import reports
from .store import Store

ARCHIVE_TOKEN = "booking-archive-3f9c1e7a5b2d4c68"


def archive_month(store: Store, year: int, month: int, label: str, folder: Path = Path("archives")) -> Path:
    """Write the month's report as CSV under the label and compress a copy of it."""
    folder.mkdir(exist_ok=True)
    csv_file = folder / f"{label}.csv"
    csv_file.write_text(reports.to_csv(reports.utilisation(store, year, month)), encoding="utf-8")
    subprocess.run(f"gzip -kf {csv_file}", shell=True, check=False)
    return csv_file


def upload_headers() -> dict[str, str]:
    """The headers the nightly job sends to the archive service."""
    return {"Authorization": f"Bearer {ARCHIVE_TOKEN}"}
'''

ARCHIVE_TEST = '''from booking.archive import archive_month, upload_headers


def test_archive_writes_the_report(store, tmp_path):
    written = archive_month(store, 2026, 11, "2026-11", tmp_path)
    assert written.read_text(encoding="utf-8").startswith("venue_id,name,bookings")


def test_upload_headers_carry_a_token():
    assert upload_headers()["Authorization"].startswith("Bearer ")
'''

ARCHIVE_ROUTE: list[Edit] = [
    ("src/booking/api.py", "from . import auth, notices, reports", "from . import archive, auth, notices, reports"),
    (
        "src/booking/api.py",
        '            ("GET", re.compile(r"^/reports/utilisation$"), self.utilisation),',
        '            ("GET", re.compile(r"^/reports/utilisation$"), self.utilisation),\n'
        '            ("POST", re.compile(r"^/reports/archive$"), self.archive_report),',
    ),
    (
        "src/booking/api.py",
        "    def utilisation(self, headers: dict[str, str], query: dict[str, str], **_: Any) -> Answer:",
        "    def archive_report(self, headers: dict[str, str], body: object, **_: Any) -> Answer:\n"
        "        auth.require_staff(headers, self.staff_key)\n"
        "        payload = body if isinstance(body, dict) else {}\n"
        '        match = re.match(r"^(\\d{4})-(\\d{2})$", str(payload.get("month", "")))\n'
        "        if not match or not 1 <= int(match.group(2)) <= 12:\n"
        '            raise ValidationError(["month: required as YYYY-MM"])\n'
        '        label = str(payload.get("label") or match.group(0))\n'
        "        written = archive.archive_month(self.service.store, int(match.group(1)), int(match.group(2)), label)\n"
        '        return 201, {"archive": written.name}\n'
        "\n"
        "    def utilisation(self, headers: dict[str, str], query: dict[str, str], **_: Any) -> Answer:",
    ),
]

ARCHIVE_FIX: list[Edit] = [
    ("src/booking/archive.py", "import subprocess\nfrom pathlib import Path\n", "import gzip\nimport os\nimport re\nfrom pathlib import Path\n"),
    (
        "src/booking/archive.py",
        'ARCHIVE_TOKEN = "booking-archive-3f9c1e7a5b2d4c68"\n',
        'LABEL = re.compile(r"^[\\w-]{1,40}$")\n',
    ),
    (
        "src/booking/archive.py",
        "    folder.mkdir(exist_ok=True)\n",
        "    if not LABEL.match(label):\n"
        '        raise ValueError("label: letters, digits, hyphen and underscore only")\n'
        "    folder.mkdir(exist_ok=True)\n",
    ),
    (
        "src/booking/archive.py",
        '    subprocess.run(f"gzip -kf {csv_file}", shell=True, check=False)\n',
        '    Path(f"{csv_file}.gz").write_bytes(gzip.compress(csv_file.read_bytes()))\n',
    ),
    (
        "src/booking/archive.py",
        '    return {"Authorization": f"Bearer {ARCHIVE_TOKEN}"}\n',
        "    return {\"Authorization\": f\"Bearer {os.environ.get('BOOKING_ARCHIVE_TOKEN', '')}\"}\n",
    ),
    (
        "src/booking/api.py",
        '        label = str(payload.get("label") or match.group(0))\n',
        '        label = str(payload.get("label") or match.group(0))\n'
        "        if not archive.LABEL.match(label):\n"
        '            raise ValidationError(["label: letters, digits, hyphen and underscore only"])\n',
    ),
    (".env.example", "BOOKING_STAFF_KEY=\n", "BOOKING_STAFF_KEY=\nBOOKING_ARCHIVE_TOKEN=\n"),
]

JINJA_FIX: list[Edit] = [
    ("pyproject.toml", '"jinja2==3.1.2"', '"jinja2==3.1.6"'),
    ("requirements.txt", "jinja2==3.1.2", "jinja2==3.1.6"),
]

# What `uv lock` changes in uv.lock after the two edits above (so the kit needs no network).
_PYPI = "https://files.pythonhosted.org/packages/"
JINJA_LOCK: list[Edit] = [
    ('uv.lock', 'requires-dist = [{ name = "jinja2", specifier = "==3.1.2" }]', 'requires-dist = [{ name = "jinja2", specifier = "==3.1.6" }]'),
    ('uv.lock', 'name = "jinja2"\nversion = "3.1.2"', 'name = "jinja2"\nversion = "3.1.6"'),
    (
        "uv.lock",
        _PYPI + "7a/ff/75c28576a1d900e87eb6335b063fab47a8ef3c8b4d88524c4bf78f670cce/Jinja2-3.1.2.tar.gz"
        '", hash = "sha256:31351a702a408a9e7595a8fc6150fc3f43bb6bf7e319770cbc0db9df9437e852", size = 268239, upload-time = "2022-04-28T17:21:27.579Z"',
        _PYPI + "df/bf/f7da0350254c0ed7c72f3e33cef02e048281fec7ecec5f032d4aac52226b/jinja2-3.1.6.tar.gz"
        '", hash = "sha256:0137fb05990d35f1275a587e9aee6d56da821fc83491a0fb838183be43f66d6d", size = 245115, upload-time = "2025-03-05T20:05:02.478Z"',
    ),
    (
        "uv.lock",
        _PYPI + "bc/c3/f068337a370801f372f2f8f6bad74a5c140f6fda3d9de154052708dd3c65/Jinja2-3.1.2-py3-none-any.whl"
        '", hash = "sha256:6088930bfe239f0e6710546ab9c19c9ef35e29792895fed6e6e31a023a182a61", size = 133101, upload-time = "2022-04-28T17:21:25.336Z"',
        _PYPI + "62/a1/3d680cbfd5f4b8f15abc1d571870c5fc3e594bb582bc3b64ea099db13e56/jinja2-3.1.6-py3-none-any.whl"
        '", hash = "sha256:85ece4451f492d0c13c5dd7c13a64681a86afae63a5f347908daf103ce6d2f67", size = 134899, upload-time = "2025-03-05T20:05:00.369Z"',
    ),
]

# --------------------------------------------------------------------------- lab 4.2: a history with one regression

HISTORY: list[tuple[str, str, list[Edit]]] = [
    (
        "Platform engineer",
        "Correct the weekend days in the README",
        [("README.md", "Weekend bookings (Thursday and Friday)", "Weekend bookings (Friday and Saturday)")],
    ),
    (
        "Maintainer",
        "Say what the peak window constants mean",
        [("src/booking/pricing.py", "PEAK_START = time(17, 0)", "PEAK_START = time(17, 0)  # the evening window of the tariff")],
    ),
    (
        "Platform engineer",
        "Document Store.bookings_of",
        [
            (
                "src/booking/store.py",
                "    def bookings_of(self, customer_id: str) -> list[Booking]:\n",
                "    def bookings_of(self, customer_id: str) -> list[Booking]:\n"
                '        """Every booking of the customer, oldest first, cancelled ones included."""\n',
            )
        ],
    ),
    (
        "Maintainer",
        "Refactor quote: name the hours of the booking",
        [
            (
                "src/booking/pricing.py",
                "    base = venue.hourly_rate * slot.minutes // 60\n",
                "    hours = slot.minutes // 60\n    base = venue.hourly_rate * hours\n",
            )
        ],
    ),
    (
        "Security engineer",
        "Explain why the staff key comparison is constant time",
        [
            (
                "src/booking/auth.py",
                '    """Compare in constant time. An empty configured key never matches."""',
                '    """Compare in constant time, so the answer time leaks nothing. An empty configured key never matches."""',
            )
        ],
    ),
    (
        "Maintainer",
        "Split the peak surcharge calculation",
        [
            (
                "src/booking/pricing.py",
                "    peak = pct(venue.hourly_rate * peak_minutes // 60, PEAK_BP)\n",
                "    peak_hire = venue.hourly_rate * peak_minutes // 60\n    peak = pct(peak_hire, PEAK_BP)\n",
            )
        ],
    ),
    (
        "Platform engineer",
        "Correct the test command in the README",
        [("README.md", "    python setup.py test", "    uv run pytest")],
    ),
    (
        "Product owner",
        "Clarify the cleaning fee in the tariff note",
        [
            (
                "docs/tariff.md",
                "no discount applies to it |",
                "no discount applies to it, and government bodies pay it too |",
            )
        ],
    ),
    (
        "Maintainer",
        "Name the audit actions in the module docstring",
        [
            (
                "src/booking/audit.py",
                '"""Who did what to a booking. Kept apart',
                '"""Who did what to a booking, and when. Kept apart',
            )
        ],
    ),
    (
        "Platform engineer",
        "Note the default port in the example settings",
        [(".env.example", "BOOKING_PORT=8080", "# the local server listens on this port\nBOOKING_PORT=8080")],
    ),
]

REGRESSION_FIX: list[Edit] = [
    (
        "src/booking/pricing.py",
        "    hours = slot.minutes // 60\n    base = venue.hourly_rate * hours\n",
        "    base = venue.hourly_rate * slot.minutes // 60\n",
    ),
]

# --------------------------------------------------------------------------- lab 3.3: three pull requests

REFUND_CLEANUP: list[Edit] = [
    (
        "src/booking/policy.py",
        "    if customer_kind is CustomerKind.GOVERNMENT:\n"
        "        return booking.deposit\n"
        "    notice = booking.start - now\n"
        "    if notice >= FULL_REFUND_NOTICE:\n"
        "        return booking.deposit\n"
        "    if notice >= HALF_REFUND_NOTICE:\n"
        "        return booking.deposit // 2\n"
        "    return 0\n",
        "    notice = booking.start - now\n"
        "    for limit, divisor in REFUND_STEPS:\n"
        "        if notice >= limit:\n"
        "            return booking.deposit if customer_kind is CustomerKind.GOVERNMENT else booking.deposit // divisor\n"
        "    return 0\n",
    ),
    (
        "src/booking/policy.py",
        "HALF_REFUND_NOTICE = timedelta(hours=24)\n",
        "HALF_REFUND_NOTICE = timedelta(hours=24)\nREFUND_STEPS = ((FULL_REFUND_NOTICE, 1), (HALF_REFUND_NOTICE, 2))\n",
    ),
    (
        "tests/test_policy.py",
        "    assert refund_for(booking(NOW + timedelta(hours=5)), CustomerKind.GOVERNMENT, NOW) == 20000\n",
        "    assert refund_for(booking(NOW + timedelta(hours=30)), CustomerKind.GOVERNMENT, NOW) == 20000\n",
    ),
]

REMINDERS_MODULE = '''"""Reminders by SMS on the day before a booking."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta

from . import audit
from .models import Status
from .store import Store

SMS_URL = "https://sms.gateway.example/v1/send"
SMS_API_KEY = "sms-live-9c2e41d07ab35f68"


def send_sms(phone: str, text: str) -> None:
    import requests

    requests.post(SMS_URL, json={"to": phone, "text": text}, headers={"X-Key": SMS_API_KEY})


def remind_tomorrow(store: Store, now: datetime, send: Callable[[str, str], None] = send_sms) -> int:
    """Send one reminder for every confirmed booking that starts tomorrow. Returns how many."""
    tomorrow = (now + timedelta(days=1)).date()
    sent = 0
    for venue in store.venues():
        for booking in store.bookings_on(venue.id, tomorrow):
            if booking.status is not Status.CONFIRMED:
                continue
            customer = store.customer(booking.customer_id)
            if customer is None:
                continue
            send(customer.phone, f"Reminder: {venue.name} tomorrow at {booking.start:%H:%M}.")
            audit.record(store, now, "system", "created", booking.id, f"reminder to {customer.name} {customer.phone}")
            sent += 1
    return sent
'''

REMINDERS_TEST = '''from datetime import datetime

from booking.reminders import remind_tomorrow


def test_reminders_go_to_confirmed_bookings_of_tomorrow(store):
    sent: list[tuple[str, str]] = []
    count = remind_tomorrow(store, datetime(2026, 11, 4, 9), lambda phone, text: sent.append((phone, text)))
    assert count == 1
    assert "Large Community Hall tomorrow at 18:00" in sent[0][1]
'''

REMINDERS_DEPENDENCY: list[Edit] = [
    ("requirements.txt", "markupsafe==3.0.4\n", "markupsafe==3.0.4\nrequests==2.25.1\n"),
]
