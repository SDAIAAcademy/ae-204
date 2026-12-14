"""Run the booking assistant and its stand-in model by hand, to look at them with curl.

    uv run python tools/assist.py standin                         # the model on port 8901
    uv run python tools/assist.py standin down=true               # ... with a fault on
    uv run python tools/assist.py standin slow_every=4 slow_ms=1500
    uv run python tools/assist.py serve                           # The booking assistant on port 8090

Faults are the fields of booking.assist.standin.Faults. Stop either with Ctrl+C.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from booking.assist import app, service  # noqa: E402
from booking.assist.standin import Faults, StandIn  # noqa: E402


def value(text: str) -> object:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def main(arguments: list[str]) -> int:
    if not arguments or arguments[0] not in ("standin", "serve"):
        print(__doc__)
        return 2
    if arguments[0] == "serve":
        port = int(arguments[1]) if len(arguments) > 1 else 8090
        service.serve(app.build(db="assist.sqlite", jobs_db="jobs.sqlite"), port)
        return 0
    faults = dict(a.split("=", 1) for a in arguments[1:] if "=" in a)
    standin = StandIn(Faults(**{name: value(text) for name, text in faults.items()})).start(8901)
    print(f"stand-in model on {standin.url} with {standin.faults}")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        standin.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
