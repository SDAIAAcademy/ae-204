import pytest

from dawr import Queue, QueueError, Service

ALL = set(Service)


def test_codes_count_per_service():
    queue = Queue()
    assert queue.take(Service.BOOKINGS, 0).code == "B-001"
    assert queue.take(Service.PAYMENTS, 1).code == "P-001"
    assert queue.take(Service.BOOKINGS, 2).code == "B-002"


def test_first_come_first_served():
    queue = Queue()
    queue.take(Service.BOOKINGS, 0)
    queue.take(Service.BOOKINGS, 1)
    assert queue.call_next(ALL).code == "B-001"
    assert queue.call_next(ALL).code == "B-002"


def test_a_counter_calls_only_its_services():
    queue = Queue()
    queue.take(Service.COMPLAINTS, 0)
    queue.take(Service.PAYMENTS, 1)
    assert queue.call_next({Service.PAYMENTS}).code == "P-001"
    assert queue.call_next({Service.PAYMENTS}) is None


def test_priority_is_called_first():
    queue = Queue()
    queue.take(Service.BOOKINGS, 0)
    queue.take(Service.BOOKINGS, 1, priority=True)
    assert queue.call_next(ALL).code == "B-002"


def test_empty_queue():
    assert Queue().call_next(ALL) is None


def test_position_counts_the_same_service():
    queue = Queue()
    queue.take(Service.BOOKINGS, 0)
    queue.take(Service.PAYMENTS, 1)
    queue.take(Service.BOOKINGS, 2)
    assert queue.position("B-002") == 1


def test_unknown_ticket():
    with pytest.raises(QueueError):
        Queue().position("B-999")


def test_longest_wait():
    queue = Queue()
    queue.take(Service.BOOKINGS, 5)
    queue.take(Service.PAYMENTS, 9)
    assert queue.longest_wait(20) == 15
