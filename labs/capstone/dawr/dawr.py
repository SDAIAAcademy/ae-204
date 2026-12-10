"""Dawr: queue tickets for a service counter.

A visitor takes a ticket for a service. A counter calls the next ticket it can serve. Priority
tickets (older visitors, people with disabilities) are called first, but never more than two
in a row while a regular ticket is waiting. Nothing here reads the clock.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

MAX_PRIORITY_IN_A_ROW = 2
MAX_WAITING = 200


class Service(str, Enum):
    BOOKINGS = "bookings"
    PAYMENTS = "payments"
    COMPLAINTS = "complaints"


PREFIX = {Service.BOOKINGS: "B", Service.PAYMENTS: "P", Service.COMPLAINTS: "C"}


@dataclass(frozen=True)
class Ticket:
    code: str
    service: Service
    priority: bool
    taken_at_minute: int


class QueueError(ValueError):
    """The queue cannot do what was asked."""


@dataclass
class Queue:
    waiting: list[Ticket] = field(default_factory=list)
    counters: dict[Service, int] = field(default_factory=dict)
    priority_streak: int = 0

    def take(self, service: Service, minute: int, priority: bool = False) -> Ticket:
        """Issue the next ticket of a service, such as B-007."""
        if len(self.waiting) >= MAX_WAITING:
            raise QueueError("the queue is full")
        number = self.counters.get(service, 0) + 1
        self.counters[service] = number
        ticket = Ticket(f"{PREFIX[service]}-{number:03d}", service, priority, minute)
        self.waiting.append(ticket)
        return ticket

    def call_next(self, serves: set[Service]) -> Ticket | None:
        """The next ticket for a counter that serves these services, or None when nobody waits."""
        mine = [t for t in self.waiting if t.service in serves]
        if not mine:
            return None
        priority = [t for t in mine if t.priority]
        regular = [t for t in mine if not t.priority]
        if priority and (self.priority_streak < MAX_PRIORITY_IN_A_ROW or not regular):
            chosen = priority[0]
            self.priority_streak += 1
        else:
            chosen = regular[0]
            self.priority_streak = 0
        self.waiting.remove(chosen)
        return chosen

    def position(self, code: str) -> int:
        """How many tickets of the same service wait before this one."""
        for index, ticket in enumerate(self.waiting):
            if ticket.code == code:
                return sum(1 for t in self.waiting[:index] if t.service is ticket.service)
        raise QueueError(f"no waiting ticket {code}")

    def longest_wait(self, minute: int) -> int:
        """The wait of the ticket that has waited longest, in minutes; 0 for an empty queue."""
        return max((minute - t.taken_at_minute for t in self.waiting), default=0)
