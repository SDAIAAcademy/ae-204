"""Synthetic booking requests for the booking assistant, written the way people type them.

The list is generated from a fixed seed, so every machine gets the same requests in the same
order. Customers are coded labels; no person, place or organisation is named. About a third
of the requests repeat an earlier one, as the partner portal's templates do, sometimes with a
change of case or spacing. A few ask for more people than the venue holds, on purpose.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date, timedelta

# venue id: capacity (from the booking-service seed data)
CAPACITY = {
    "V-01": 300, "V-02": 180, "V-03": 80, "V-04": 30, "V-05": 8,
    "V-06": 24, "V-07": 12, "V-08": 20, "V-09": 35, "V-10": 500,
}
PURPOSES = {
    "meeting": ("meeting", "اجتماع"),
    "training": ("training day", "يوم تدريبي"),
    "sport": ("football match", "مباراة كرة قدم"),
    "event": ("family event", "مناسبة عائلية"),
    "exhibition": ("exhibition", "معرض"),
}
EN = [
    "Please book {v} on {d} from {h}:00 for {n} hours, {a} people, {p}.",
    "I need {v} on {d}, starting {h}:00, for {n} hours. We are {a} people ({p}).",
]
AR = [
    "أرغب في حجز {v} يوم {d} من الساعة {h}:00 لمدة {n} ساعات لعدد {a} أشخاص ({p}).",
    "نحتاج {v} بتاريخ {d} من الساعة {h}:00 لمدة {n} ساعات، العدد {a} ({p}).",
]


@dataclass(frozen=True)
class Request:
    id: str
    customer: str
    lang: str
    text: str


def requests(n: int = 120, seed: int = 2026, repeat_share: float = 0.35) -> list[Request]:
    """`n` requests; `repeat_share` of them repeat an earlier text (0 gives all different texts)."""
    rng = random.Random(seed)
    out: list[Request] = []
    first = date(2026, 11, 2)
    for i in range(n):
        if out and rng.random() < repeat_share:
            earlier = rng.choice(out)
            text = earlier.text
            if rng.random() < 0.4:
                text = "  " + text.replace("Please", "please").replace(" on ", "  on ")
            out.append(Request(f"R-{i + 1:04d}", earlier.customer, earlier.lang, text))
            continue
        venue = rng.choice(sorted(CAPACITY))
        purpose = rng.choice(sorted(PURPOSES))
        lang = "ar" if rng.random() < 0.4 else "en"
        hours = rng.randint(2, 4)
        start = rng.randint(8, 19 - hours)
        attendees = rng.randint(2, CAPACITY[venue])
        if i % 37 == 11:  # planted: more people than the venue holds
            attendees = CAPACITY[venue] + 10
        day = first + timedelta(days=rng.randint(0, 48))
        template = rng.choice(AR if lang == "ar" else EN)
        word = PURPOSES[purpose][1 if lang == "ar" else 0]
        text = template.format(v=venue, d=day.isoformat(), h=start, n=hours, a=attendees, p=word)
        out.append(Request(f"R-{i + 1:04d}", f"C-{rng.randint(100, 999):04d}", lang, text))
    return out


def normalise(text: str) -> str:
    """The form two requests share when they differ only in case or spacing."""
    return " ".join(text.split()).casefold()
