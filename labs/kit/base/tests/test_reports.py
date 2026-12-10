from hajz.reports import to_csv, utilisation


def test_utilisation_counts_active_bookings(store):
    usage = {row.venue_id: row for row in utilisation(store, 2026, 11)}
    assert usage["V-07"].bookings == 2
    assert usage["V-07"].hours == 6.0
    assert usage["V-04"].bookings == 1
    assert usage["V-04"].cancelled == 1
    assert usage["V-06"].bookings == 0


def test_revenue_counts_confirmed_only(store):
    usage = {row.venue_id: row for row in utilisation(store, 2026, 11)}
    assert usage["V-07"].revenue == 20700
    assert usage["V-05"].revenue == 0


def test_csv_has_a_row_per_venue(store):
    lines = to_csv(utilisation(store, 2026, 11)).splitlines()
    assert len(lines) == 11
    assert lines[7] == "V-07,Meeting Room Najd,2,6.0,207.00,0"
