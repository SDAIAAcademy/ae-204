# The booking service: notes for coding agents

This is the venue booking service of a city's digital-services unit: Python 3.11+, standard
library plus Jinja2, SQLite, no web framework. The README is out of date; trust this file.

## Commands

Run all four before you say a change is done. Every command runs from the repository root.

- Tests: `uv run pytest`
- One test file: `uv run pytest tests/test_pricing.py`
- Lint: `uv run ruff check .`
- Types: `uv run mypy`
- Security scan: `uv run bandit -r src -q`

## Layout

- `src/booking/api.py`: HTTP shapes only. A route is a line in `Api.routes` and a handler method.
- `src/booking/service.py`: the only module that changes a booking.
- `src/booking/policy.py`, `pricing.py`, `timeslots.py`: pure rules. No clock, no database.
- `src/booking/store.py`: the only module that writes SQL. Parameterised queries only.
- `tests/`: one file per module. `tests/conftest.py` has the fixtures and `booking_payload`.
- `docs/tariff.md`: the approved price and refund rules. The code follows it, not the reverse.

## Rules

- Money is an integer number of halalas. Never a float.
- A slot is half-open: it includes its start and excludes its end.
- "Today" in the tests is Sunday 1 November 2026 at 09:00 (`seed.TODAY`).
- A new rule gets a test for each side of its boundary.
- Never edit an existing test to make it pass. If a test looks wrong, stop and say so.
- Do not change a price, a refund rule or a file under `docs/` unless the task asks for it.
- No new dependency without the maintainer's agreement.
- Never read `.env`. Settings are documented in `.env.example`.
