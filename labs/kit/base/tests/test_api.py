from conftest import STAFF_KEY, booking_payload


def test_health(api):
    assert api.handle("GET", "/health") == (200, {"status": "ok"})


def test_unknown_route(api):
    status, answer = api.handle("GET", "/nothing")
    assert status == 404
    assert answer["error"] == "not_found"


def test_list_venues_by_kind(api):
    status, answer = api.handle("GET", "/venues", query={"kind": "court"})
    assert status == 200
    assert [v["id"] for v in answer["venues"]] == ["V-04", "V-05", "V-06"]


def test_list_venues_bad_kind(api):
    status, answer = api.handle("GET", "/venues", query={"kind": "castle"})
    assert status == 400
    assert answer["error"] == "invalid"


def test_get_venue(api):
    status, answer = api.handle("GET", "/venues/V-07")
    assert status == 200
    assert answer["hourly_rate_sar"] == "60.00"


def test_availability(api):
    status, answer = api.handle("GET", "/venues/V-07/availability", query={"date": "2026-11-02"})
    assert status == 200
    assert answer["free"] == [
        {"start": "08:00", "end": "09:00"},
        {"start": "12:00", "end": "13:00"},
        {"start": "16:00", "end": "20:00"},
    ]


def test_availability_needs_a_date(api):
    status, _ = api.handle("GET", "/venues/V-07/availability")
    assert status == 400


def test_quote(api):
    status, answer = api.handle("POST", "/quotes", booking_payload())
    assert status == 200
    assert answer["total_sar"] == "207.00"
    assert answer["deposit_sar"] == "100.00"


def test_create_booking(api):
    status, answer = api.handle("POST", "/bookings", booking_payload())
    assert status == 201
    assert answer["id"] == "B-0015"
    assert answer["status"] == "pending"
    assert "Booking B-0015 is registered." in answer["notice"]


def test_create_booking_arabic_notice(api):
    _, answer = api.handle("POST", "/bookings", booking_payload(lang="ar"))
    assert "تم تسجيل الحجز B-0015" in answer["notice"]


def test_create_booking_invalid_payload(api):
    status, answer = api.handle("POST", "/bookings", booking_payload(start="tomorrow", attendees="four"))
    assert status == 400
    assert len(answer["fields"]) == 2


def test_create_booking_conflict(api):
    payload = booking_payload(venue_id="V-07", customer_id="C-06", start="2026-11-02T11:00", end="2026-11-02T14:00")
    status, answer = api.handle("POST", "/bookings", payload)
    assert status == 409
    assert answer["error"] == "slot_taken"


def test_confirm_needs_staff_key(api):
    api.handle("POST", "/bookings", booking_payload())
    status, _ = api.handle("POST", "/bookings/B-0015/confirm")
    assert status == 403
    status, answer = api.handle("POST", "/bookings/B-0015/confirm", headers={"X-Api-Key": STAFF_KEY})
    assert status == 200
    assert answer["status"] == "confirmed"


def test_cancel_reports_refund(api):
    api.handle("POST", "/bookings", booking_payload())
    api.handle("POST", "/bookings/B-0015/confirm", headers={"X-Api-Key": STAFF_KEY})
    status, answer = api.handle("POST", "/bookings/B-0015/cancel", {"lang": "en"})
    assert status == 200
    assert answer["refund_sar"] == "100.00"


def test_utilisation_report_is_for_staff(api):
    status, _ = api.handle("GET", "/reports/utilisation", query={"month": "2026-11"})
    assert status == 403
    status, answer = api.handle(
        "GET", "/reports/utilisation", headers={"X-Api-Key": STAFF_KEY}, query={"month": "2026-11"}
    )
    assert status == 200
    assert answer["csv"].splitlines()[0] == "venue_id,name,bookings,hours,revenue_sar,cancelled"
