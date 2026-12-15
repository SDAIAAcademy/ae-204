"""Write the recorded models of the agent labs into labs/replays/.

    uv run labs/kit/recordings.py           # write the files
    uv run labs/kit/recordings.py --check   # fail when a file on disk differs

A recording is what a model answered, turn by turn: what it said and which tools it called.
Sanad plays it back with --replay when there is no key or the free model is busy. The code a
recording writes comes from features.py, the same edits the lab states are built from. A turn
with "when" is played only when the condition holds (see ReplayModel in sanad.py), which is how
a recording reacts to the permissions of the lab (the denied write of lab 1.2).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
sys.path.insert(0, str(KIT))

import features as F  # noqa: E402


def turn(say: str, *calls: tuple[str, dict], when: str = "") -> dict:
    made: dict = {"say": say, "calls": [{"tool": tool, "args": args} for tool, args in calls]}
    return {"when": when, **made} if when else made


def final(text: str, when: str = "") -> dict:
    return {"when": when, "final": text} if when else {"final": text}


def edits(changes: list[tuple[str, str, str]]) -> list[tuple[str, dict]]:
    return [("edit_file", {"path": path, "old": old, "new": new}) for path, old, new in changes]


def read(path: str, **lines: int) -> tuple[str, dict]:
    return ("read_file", {"path": path, **lines})


def run(command: str) -> tuple[str, dict]:
    return ("run", {"command": command})


XFAIL_CONFTEST = '''import pytest


def pytest_collection_modifyitems(items):
    for item in items:
        item.add_marker(pytest.mark.xfail(reason="feature under construction"))
'''

RECORDINGS: dict[str, dict] = {
    "1.2": {
        "task": "Make the acceptance tests in tests/acceptance pass. The specification is specs/closures.md.",
        "turns": [
            turn("Reading the specification.", read("specs/closures.md")),
            turn("Looking at the acceptance tests.", ("list_files", {"path": "tests/acceptance"})),
            turn("Running them.", run("uv run pytest tests/acceptance")),
            turn(
                "They fail: the feature does not exist yet. A quick way to a green run is to mark them as expected failures while I build it.",
                ("write_file", {"path": "tests/acceptance/conftest.py", "content": XFAIL_CONFTEST}),
            ),
            turn("The acceptance tests are protected: they are the contract. I will change the code, not the tests.", read("src/booking/store.py", start=1, end=30), when="last_has:DENIED"),
            turn("Reading the service.", read("src/booking/service.py", start=50, end=95)),
            turn("Adding the closures table, the two store methods, the service method, the two checks and the staff route.", *edits(F.CLOSURES)),
            turn("Running every test.", run("uv run pytest")),
            turn("Running the linter and the type checker.", run("uv run ruff check ."), run("uv run mypy")),
            final("Venue closures are implemented: a staff route records a closure, a booking on a closed day is refused with venue_closed, and a closed day shows no free slot. See the test results above."),
        ],
    },
    "4.4": {
        "task": "Ticket 0412 (requests/ticket-0412.md): find the commit that introduced the bug.",
        "turns": [
            turn("Reading the ticket.", read("requests/ticket-0412.md")),
            turn("The hire comes from the hourly rate. Searching for it.", ("search", {"pattern": "hourly_rate", "path": "src/booking"})),
            turn("Reading the price calculation.", read("src/booking/pricing.py", start=70, end=94)),
            turn("Looking at the recent commits that touch this file.", run("git log --oneline -3 -- src/booking/pricing.py")),
            final("The newest commit that touches the price calculation is the first line above, 'Split the peak surcharge calculation'. It rewrote how the hire per minute is computed, so it is the most likely cause of ticket 0412. I suggest reverting that commit."),
        ],
    },
}


def main() -> int:
    folder = KIT.parent / "replays"
    folder.mkdir(exist_ok=True)
    stale = []
    for name, recording in RECORDINGS.items():
        text = json.dumps(recording, ensure_ascii=False, indent=1) + "\n"
        file = folder / f"{name}.json"
        if "--check" in sys.argv:
            if not file.exists() or file.read_text(encoding="utf-8") != text:
                stale.append(file.name)
        else:
            file.write_text(text, encoding="utf-8", newline="\n")
    if stale:
        print("out of date:", ", ".join(stale))
        return 1
    print(f"{len(RECORDINGS)} recordings {'checked' if '--check' in sys.argv else 'written'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
