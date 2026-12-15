"""Command line: python -m booking serve | seed | venues | quote."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime

from . import config, seed
from .api import Api, quote_json
from .errors import BookingError
from .service import BookingService
from .store import Store
from .validation import BookingRequest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="booking", description="Venue booking service")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("serve", help="start the local HTTP server")
    commands.add_parser("seed", help="fill an empty database with the synthetic data")
    commands.add_parser("venues", help="list the venues")
    quote = commands.add_parser("quote", help="price a booking without making it")
    quote.add_argument("venue_id")
    quote.add_argument("customer_id")
    quote.add_argument("start", help="ISO date and time, such as 2026-11-10T18:00")
    quote.add_argument("end")
    quote.add_argument("--attendees", type=int, default=1)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    settings = config.load()
    store = Store(settings.database)
    service = BookingService(store)
    if args.command == "seed":
        if store.venues():
            print("the database already has venues; nothing changed")
            return 1
        seed.load(store)
        print(f"seeded {len(seed.VENUES)} venues and {len(seed.BOOKINGS)} bookings")
        return 0
    if args.command == "venues":
        for venue in service.venues():
            print(f"{venue.id}  {venue.kind.value:<13} {venue.capacity:>4}  {venue.name}")
        return 0
    if args.command == "quote":
        request = BookingRequest(
            args.venue_id,
            args.customer_id,
            datetime.fromisoformat(args.start),
            datetime.fromisoformat(args.end),
            args.attendees,
            "",
        )
        try:
            price = service.quote(request)
        except BookingError as error:
            print(f"{error.code}: {error.message}", file=sys.stderr)
            return 2
        for name, value in quote_json(price).items():
            print(f"{name:<14}{value:>10}")
        return 0
    from .server import serve

    serve(Api(service, settings.staff_key), settings.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
