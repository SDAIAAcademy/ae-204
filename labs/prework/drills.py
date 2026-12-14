"""The "predict the output" drills of the pre-work, runnable: predict first, then run this."""

from collections import namedtuple
from datetime import datetime


def pct(amount: int, basis_points: int) -> int:
    return (amount * basis_points + 5000) // 10000


def sar(halalas: int) -> str:
    sign = "-" if halalas < 0 else ""
    whole, part = divmod(abs(halalas), 100)
    return f"{sign}{whole}.{part:02d}"


Slot = namedtuple("Slot", "start end")


def overlaps(a: Slot, b: Slot) -> bool:
    return a.start < b.end and b.start < a.end


def free_slots() -> tuple[list[tuple[int, int]], int]:
    taken = [(13, 16), (9, 12)]
    cursor, close, free, entered = 8, 20, [], 0
    for start, end in sorted(taken):
        entered += 1
        if start > cursor:
            free.append((cursor, start))
        cursor = max(cursor, end)
    if cursor < close:
        free.append((cursor, close))
    return free, entered


def deposit_for(total: int) -> int:
    return min(total, max(10000, (total * 2000 + 5000) // 10000))


def at(hour: int) -> datetime:
    return datetime(2026, 11, 10, hour)


def answers() -> dict[str, object]:
    a, b, c = Slot(at(9), at(11)), Slot(at(10), at(12)), Slot(at(11), at(12))
    values = {"BOOKING_PORT": "8080"}
    try:
        int(values.get("BOOKING_STAFF_KEY", ""))
        p6 = "no exception"
    except ValueError as error:
        p6 = f"the third line raises ValueError: {error}"
    return {
        "P1": (pct(10000, 1500), pct(333, 1500), pct(3, 5000)),
        "P2": (sar(12550), sar(5), sar(-1200)),
        "P3": (overlaps(a, b), overlaps(a, c), overlaps(b, c)),
        "P4": free_slots(),
        "P5": (deposit_for(138000), deposit_for(20000), deposit_for(6900)),
        "P6": p6,
    }


if __name__ == "__main__":
    for drill, answer in answers().items():
        print(drill, answer)
