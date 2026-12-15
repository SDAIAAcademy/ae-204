# Venue booking service

This is the venue booking service of a city's digital-services unit. Residents, companies,
charities and government bodies book public halls, sports courts, meeting rooms and one
exhibition space by the hour.

## Getting started

The service uses the Python standard library and Jinja2; there is no web framework.

    uv sync
    uv run python -m booking seed
    uv run python -m booking serve

The server listens on port 8080 of this machine only.

## Tests

    uv run pytest
    uv run ruff check .
    uv run mypy

All three must pass before a merge.

## Layout

- `src/booking/` holds the service; `docs/architecture.md` says how a request travels
- `src/booking/templates/` holds the notice templates
- `tests/` holds the tests, one file per module

## Pricing

The rules are in `docs/tariff.md`. Weekend bookings (Friday and Saturday) cost 25% more.
Charities pay half of the hire. VAT is 15%. The deposit is 20% of the total, at least SAR 100.

## Contact

Maintainer: maintainer@unit.example, the digital-services unit.
