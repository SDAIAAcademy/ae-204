# Venue booking service

This is the venue booking service of a city's digital-services unit. Residents, companies,
charities and government bodies book public halls, sports courts, meeting rooms and one
exhibition space by the hour.

## Getting started

The service is a Flask application. Install the requirements and start it:

    pip install -r requirements.txt
    python app/main.py

The server listens on port 5000.

## Tests

Run the test suite with:

    python setup.py test

All tests must pass before a merge. Coverage reports are written to `htmlcov/`.

## Layout

- `app/` holds the application: `main.py`, `routes.py`, `pricing.py`
- `app/templates/` holds the notice templates
- `tests/` holds the tests

## Pricing

Weekend bookings (Thursday and Friday) cost 25% more. Charities get 30% off.
VAT is 15%. The deposit is 20% of the total.

## Contact

Maintainer: the platform team of the digital-services unit.
