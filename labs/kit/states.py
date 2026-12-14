"""Where every lab starts: the branches of the booking-service repository, as commits on top of main.

A branch is (parent, commits); a commit is (author, message, operations); an operation is
("edits", list), ("overlay", folder under kit/overlay) or ("write", path, text). setup.py
turns this into one git repository with fixed authors and dates, so every participant has
the same commit ids.
"""

from __future__ import annotations

import features as F

MAINTAINER, PRODUCT_OWNER, SECURITY, PLATFORM = "Maintainer", "Product owner", "Security engineer", "Platform engineer"
AGENT_NOTE = "\n\nWritten by the coding agent Sanad; reviewed by nobody yet."

AGENTS_MD = (PLATFORM, "Add AGENTS.md for coding agents", [("overlay", "agents")])
JINJA_BUMP = (SECURITY, "Update Jinja2 to 3.1.6", [("edits", F.JINJA_FIX), ("edits", F.JINJA_LOCK)])
ASSIST = (PLATFORM, "Add the booking assistant: booking requests in people's words, read by a hosted model", [("overlay", "assist")])
ARCHIVE = (
    MAINTAINER,
    "Add a monthly archive of the utilisation report" + AGENT_NOTE,
    [
        ("write", "src/booking/archive.py", F.ARCHIVE_MODULE),
        ("write", "tests/test_archive.py", F.ARCHIVE_TEST),
        ("edits", F.ARCHIVE_ROUTE),
    ],
)

Commit = tuple[str, str, list[tuple]]

BRANCHES: dict[str, tuple[str, list[Commit]]] = {
    "lab/1.1": (
        "main",
        [
            (PLATFORM, "Tidy the comparison helpers in timeslots", [("edits", F.OVERLAP_TIDY)]),
            (MAINTAINER, "Add ticket 0398 and a failing test for it", [("overlay", "ticket-0398"), ("edits", F.BACK_TO_BACK_TEST)]),
        ],
    ),
    "lab/1.2": ("main", [AGENTS_MD, (PRODUCT_OWNER, "Add the specification for venue closures", [("overlay", "spec-closures")])]),
    "lab/1.3": ("main", [AGENTS_MD, (MAINTAINER, "Add the review checklist", [("overlay", "checklist")])]),
    "pr/1": ("lab/1.3", [(PLATFORM, "Bring the README in line with the code" + AGENT_NOTE, [("overlay", "pr1")])]),
    "pr/2": (
        "lab/1.3",
        [
            (
                PLATFORM,
                "Send SMS reminders on the day before a booking" + AGENT_NOTE,
                [
                    ("write", "src/booking/reminders.py", F.REMINDERS_MODULE),
                    ("write", "tests/test_reminders.py", F.REMINDERS_TEST),
                    ("edits", F.REMINDERS_DEPENDENCY),
                ],
            )
        ],
    ),
    "pr/3": ("lab/1.3", [(MAINTAINER, "Simplify the refund rule (no change in behaviour)" + AGENT_NOTE, [("edits", F.REFUND_CLEANUP)])]),
    "lab/1.4": ("main", [AGENTS_MD, ARCHIVE]),
    "lab/2.1": ("main", [AGENTS_MD, ASSIST]),
    "lab/2.2": ("main", [AGENTS_MD, ASSIST]),
    "lab/2.3": ("main", [AGENTS_MD, ASSIST]),
    "lab/2.4": ("main", [AGENTS_MD, ASSIST]),
    "lab/3.1": ("main", [AGENTS_MD, ASSIST]),
    "lab/3.2": ("main", [AGENTS_MD, ASSIST]),
    "lab/3.3": ("main", [AGENTS_MD, ASSIST]),
    "lab/3.4": ("main", [AGENTS_MD, ASSIST]),
    "lab/4.1": ("main", [AGENTS_MD, ASSIST]),
    "lab/4.2": ("main", [AGENTS_MD, JINJA_BUMP]),
    "seeded/4.2": ("lab/4.2", [ARCHIVE]),
    "fix/4.2": ("seeded/4.2", [(SECURITY, "Archive without a shell and without a token in the code", [("edits", F.ARCHIVE_FIX)])]),
    "lab/4.3": ("main", [AGENTS_MD, ASSIST]),
    "lab/4.4": (
        "main",
        [(author, message, [("edits", edits)]) for author, message, edits in F.HISTORY]
        + [(PRODUCT_OWNER, "Add ticket 0412", [("overlay", "ticket-0412")])],
    ),
}

# The branches a lab needs besides its own.
EXTRA = {"1.3": ["pr/1", "pr/2", "pr/3"], "4.2": ["seeded/4.2", "fix/4.2"]}
LABS = [name.split("/")[1] for name in BRANCHES if name.startswith("lab/")]
