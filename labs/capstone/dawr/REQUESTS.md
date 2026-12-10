# Dawr: three requests to choose from

From the product owner. Dawr issues queue tickets at the unit's service counter
and tells each counter whom to call next. It is one module, `dawr.py`, with its tests.

    uv run pytest

## 1. Tell people how long they will wait

Visitors ask the guard how long it will take. Show an estimate on the ticket. It should be
honest: better a little too long than too short.

## 2. Tickets that nobody answers

A counter calls a number, nobody comes, and the clerk waits. We want to skip those and give
the person a second chance later, but not for ever.

## 3. Appointments next to walk-ins

People with an appointment should not wait behind twenty walk-ins, and walk-ins should not be
starved by appointments either. The older visitors keep their priority.
