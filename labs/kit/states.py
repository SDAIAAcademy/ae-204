"""Where every lab starts: the branches of the Hajz repository, as commits on top of main.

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
ARCHIVE = (
    MAINTAINER,
    "Add a monthly archive of the utilisation report" + AGENT_NOTE,
    [
        ("write", "src/hajz/archive.py", F.ARCHIVE_MODULE),
        ("write", "tests/test_archive.py", F.ARCHIVE_TEST),
        ("edits", F.ARCHIVE_ROUTE),
    ],
)

Commit = tuple[str, str, list[tuple]]

BRANCHES: dict[str, tuple[str, list[Commit]]] = {
    "lab/1.1": (
        "main",
        [
            (MAINTAINER, "Simplify the notice comparison in refund_for", [("edits", F.REFUND_BOUNDARY_BUG)]),
            (MAINTAINER, "Add a failing test for a refund at exactly 72 hours", [("edits", F.REFUND_BOUNDARY_TEST)]),
            (MAINTAINER, "Keep the transcript of the agent run on the refund boundary", [("overlay", "transcript-1.1")]),
        ],
    ),
    "lab/1.2": (
        "main",
        [
            (PLATFORM, "Tidy the comparison helpers in timeslots", [("edits", F.OVERLAP_TIDY)]),
            (MAINTAINER, "Add ticket 0398 and a failing test for it", [("overlay", "ticket-0398"), ("edits", F.BACK_TO_BACK_TEST)]),
        ],
    ),
    "lab/1.3": ("main", [(PRODUCT_OWNER, "Add the request to let people move a booking", [("overlay", "req-reschedule")])]),
    "lab/1.4": (
        "main",
        [
            (PRODUCT_OWNER, "Add the request to let people move a booking", [("overlay", "req-reschedule")]),
            (MAINTAINER, "Add the agreed specification for moving a booking", [("overlay", "spec-reschedule")]),
        ],
    ),
    "lab/2.1": ("main", []),
    "lab/2.2": ("main", [AGENTS_MD]),
    "lab/2.3": ("main", [AGENTS_MD, (PLATFORM, "Save the supplier's note on the padel court", [("overlay", "note-2.3")])]),
    "lab/2.4": (
        "main",
        [
            AGENTS_MD,
            (MAINTAINER, "Add the specification and the plan for moving a booking", [("overlay", "spec-reschedule"), ("overlay", "plan-reschedule")]),
        ],
    ),
    "lab/3.1": ("main", [AGENTS_MD, (PRODUCT_OWNER, "Add the specification for venue closures", [("overlay", "spec-closures")])]),
    "lab/3.2": (
        "main",
        [
            (MAINTAINER, "Add a 10% discount for bookings of six hours or more" + AGENT_NOTE, [("edits", F.LONG_DISCOUNT_BY_AGENT)]),
            (PRODUCT_OWNER, "Add the request behind the long-booking discount", [("overlay", "req-long")]),
        ],
    ),
    "lab/3.3": ("main", [AGENTS_MD, (MAINTAINER, "Add the review checklist", [("overlay", "checklist")])]),
    "pr/1": ("lab/3.3", [(PLATFORM, "Bring the README in line with the code" + AGENT_NOTE, [("overlay", "pr1")])]),
    "pr/2": (
        "lab/3.3",
        [
            (
                PLATFORM,
                "Send SMS reminders on the day before a booking" + AGENT_NOTE,
                [
                    ("write", "src/hajz/reminders.py", F.REMINDERS_MODULE),
                    ("write", "tests/test_reminders.py", F.REMINDERS_TEST),
                    ("edits", F.REMINDERS_DEPENDENCY),
                ],
            )
        ],
    ),
    "pr/3": ("lab/3.3", [(MAINTAINER, "Simplify the refund rule (no change in behaviour)" + AGENT_NOTE, [("edits", F.REFUND_CLEANUP)])]),
    "lab/3.4": ("main", [AGENTS_MD, ARCHIVE]),
    "lab/4.1": ("main", [AGENTS_MD, JINJA_BUMP]),
    "seeded/4.1": ("lab/4.1", [ARCHIVE]),
    "fix/4.1": ("seeded/4.1", [(SECURITY, "Archive without a shell and without a token in the code", [("edits", F.ARCHIVE_FIX)])]),
    "lab/4.2": (
        "main",
        [(author, message, [("edits", edits)]) for author, message, edits in F.HISTORY]
        + [(PRODUCT_OWNER, "Add ticket 0412", [("overlay", "ticket-0412")])],
    ),
    "lab/4.3": (
        "main",
        [
            AGENTS_MD,
            (MAINTAINER, "Add the specification and the plan for moving a booking", [("overlay", "req-reschedule"), ("overlay", "spec-reschedule"), ("overlay", "plan-reschedule")]),
            (MAINTAINER, "Add the reschedule rule (plan step 1)\n\nAgent: Sanad. Reviewed by the maintainer.", [("edits", F.RESCHEDULE_STEP1)]),
            (MAINTAINER, "Move a booking in the service (plan step 2)\n\nAgent: Sanad. One change outside the step was rejected in review.", [("edits", F.RESCHEDULE_STEP2)]),
            (MAINTAINER, "Add the reschedule route (plan step 3)\n\nAgent: Sanad. Reviewed by the maintainer.", [("edits", F.RESCHEDULE_STEP3)]),
            (MAINTAINER, "Describe the reschedule route (plan step 4)", [("edits", F.RESCHEDULE_STEP4)]),
        ],
    ),
    "lab/4.4": ("main", [AGENTS_MD, (MAINTAINER, "Add the review checklist and the quarter's incidents", [("overlay", "checklist"), ("overlay", "incidents")])]),
}

# The branches a lab needs besides its own.
EXTRA = {"3.3": ["pr/1", "pr/2", "pr/3"], "4.1": ["seeded/4.1", "fix/4.1"]}
LABS = [name.split("/")[1] for name in BRANCHES if name.startswith("lab/")]
