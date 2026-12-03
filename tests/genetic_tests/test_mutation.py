import random

from algorithms.GA.mutation import mutate
from core.models import Assignment, Timetable

from tests.genetic_tests.conftest import assignment_snapshot


class FixedRNG:
    """Always chooses the first available option and the lowest integer."""

    def random(self):
        return 0.0

    def randrange(self, *args):
        return 0

    def choice(self, sequence):
        return sequence[0]

    def randint(self, a, b):
        return a


def test_mutation_returns_timetable(problem, timetable):
    result = mutate(
        timetable,
        problem,
        rng=random.Random(42),
        mutation_rate=1.0,
    )

    assert isinstance(result, Timetable)


def test_mutation_does_not_modify_original(problem, timetable):
    before = assignment_snapshot(timetable)

    mutate(
        timetable,
        problem,
        rng=random.Random(42),
        mutation_rate=1.0,
    )

    assert assignment_snapshot(timetable) == before


def test_mutation_returns_independent_assignment_list(problem, timetable):
    result = mutate(
        timetable,
        problem,
        rng=random.Random(42),
        mutation_rate=0.0,
    )

    assert result is not timetable
    assert result.assignments is not timetable.assignments


def test_zero_mutation_rate_preserves_assignments(problem, timetable):
    before = assignment_snapshot(timetable)

    result = mutate(
        timetable,
        problem,
        rng=random.Random(42),
        mutation_rate=0.0,
    )

    assert assignment_snapshot(result) == before


def test_mutation_rate_one_changes_selected_assignment(problem):
    timetable = Timetable([
        Assignment(
            session_id=1,
            room_id=2,
            day=1,
            start_slot=2,
        )
    ])

    result = mutate(
        timetable,
        problem,
        rng=FixedRNG(),
        mutation_rate=1.0,
    )

    old_assignment = timetable.assignments[0]
    new_assignment = result.assignments[0]

    assert (
        new_assignment.room_id,
        new_assignment.day,
        new_assignment.start_slot,
    ) != (
        old_assignment.room_id,
        old_assignment.day,
        old_assignment.start_slot,
    )


def test_mutation_preserves_session_ids(problem, timetable):
    result = mutate(
        timetable,
        problem,
        rng=random.Random(42),
        mutation_rate=1.0,
    )

    original_ids = {
        assignment.session_id
        for assignment in timetable.assignments
    }

    mutated_ids = {
        assignment.session_id
        for assignment in result.assignments
    }

    assert mutated_ids == original_ids


def test_mutation_preserves_assignment_count(problem, timetable):
    result = mutate(
        timetable,
        problem,
        rng=random.Random(42),
        mutation_rate=1.0,
    )

    assert len(result.assignments) == len(timetable.assignments)


def test_mutation_uses_valid_rooms(problem, timetable):
    result = mutate(
        timetable,
        problem,
        rng=random.Random(42),
        mutation_rate=1.0,
    )

    valid_room_ids = {room.id for room in problem.rooms}

    for assignment in result.assignments:
        assert assignment.room_id in valid_room_ids


def test_mutation_uses_valid_days_and_slots(problem, timetable):
    result = mutate(
        timetable,
        problem,
        rng=random.Random(42),
        mutation_rate=1.0,
    )

    sessions = {
        session.id: session
        for session in problem.sessions
    }

    for assignment in result.assignments:
        session = sessions[assignment.session_id]

        assert 0 <= assignment.day < len(problem.days)
        assert assignment.start_slot >= 0
        assert (
            assignment.start_slot + session.duration
            <= problem.slots_per_day
        )


def test_mutation_handles_empty_timetable(problem):
    empty = Timetable(assignments=[])

    result = mutate(
        empty,
        problem,
        rng=random.Random(42),
        mutation_rate=1.0,
    )

    assert result.assignments == []
    assert result is not empty