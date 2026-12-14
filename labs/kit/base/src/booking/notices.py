"""The text sent to a customer after a booking. Arabic first, English on request."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from .models import Booking, Customer, Venue, sar

TEMPLATES = Path(__file__).parent / "templates"

_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES)),
    autoescape=select_autoescape(["html"]),
    trim_blocks=True,
)


def confirmation(booking: Booking, venue: Venue, customer: Customer, lang: str = "ar") -> str:
    """Render the confirmation notice of a booking in Arabic or English."""
    template = _env.get_template(f"confirmation_{'en' if lang == 'en' else 'ar'}.txt")
    return template.render(
        booking=booking,
        venue=venue,
        customer=customer,
        day=booking.start.strftime("%Y-%m-%d"),
        start=booking.start.strftime("%H:%M"),
        end=booking.end.strftime("%H:%M"),
        total=sar(booking.total),
        deposit=sar(booking.deposit),
    )


def cancellation(booking: Booking, refund: int, lang: str = "ar") -> str:
    template = _env.get_template(f"cancellation_{'en' if lang == 'en' else 'ar'}.txt")
    return template.render(booking=booking, refund=sar(refund))
