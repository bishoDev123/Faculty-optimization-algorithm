from types import SimpleNamespace

import pytest

from core.models import Problem, Assignment, Timetable


@pytest.fixture
def problem():
    """Create a small scheduling problem with feasible rooms and time slots."""

    problem = Problem.__new__(Problem)

    problem.days = ["Monday", "Tuesday", "Wednesday"]
    problem.slots_per_day = 6

    problem.groups = [
        SimpleNamespace(id=1, name="Group A", size=20),
        SimpleNamespace(id=2, name="Group B", size=30),
    ]

    problem.rooms = [
        SimpleNamespace(id=1, name="Room A", capacity=25),
        SimpleNamespace(id=2, name="Room B", capacity=40),
        SimpleNamespace(id=3, name="Room C", capacity=60),
    ]

    problem.sessions = [
        SimpleNamespace(
            id=1, course_id=1, lecturer_id=1,
            group_id=1, duration=2
        ),
        SimpleNamespace(
            id=2, course_id=2, lecturer_id=2,
            group_id=2, duration=1
        ),
        SimpleNamespace(
            id=3, course_id=3, lecturer_id=1,
            group_id=1, duration=2
        ),
        SimpleNamespace(
            id=4, course_id=4, lecturer_id=3,
            group_id=2, duration=1
        ),
    ]

    return problem


@pytest.fixture
def timetable():
    """Create a candidate timetable with one assignment per session."""

    return Timetable(
        assignments=[
            Assignment(session_id=1, room_id=1, day=0, start_slot=0),
            Assignment(session_id=2, room_id=2, day=0, start_slot=2),
            Assignment(session_id=3, room_id=1, day=1, start_slot=0),
            Assignment(session_id=4, room_id=3, day=2, start_slot=3),
        ]
    )


@pytest.fixture
def second_timetable():
    """Create a second candidate with the same sessions but different slots."""

    return Timetable(
        assignments=[
            Assignment(session_id=1, room_id=2, day=1, start_slot=1),
            Assignment(session_id=2, room_id=3, day=2, start_slot=0),
            Assignment(session_id=3, room_id=2, day=0, start_slot=3),
            Assignment(session_id=4, room_id=1, day=1, start_slot=4),
        ]
    )


def assignment_snapshot(timetable):
    """Convert assignments into comparable immutable values."""

    return [
        (
            a.session_id,
            a.room_id,
            a.day,
            a.start_slot,
        )
        for a in timetable.assignments
    ]