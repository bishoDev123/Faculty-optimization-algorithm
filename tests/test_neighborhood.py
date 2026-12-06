import copy
import random

import pytest

from tests.utility import sample_problem
from algorithms.GA.population import create_individual
from algorithms.MA.neighborhood import generate_neighbors
from core.models import (
    Course, LectureSession, Lecturer, Problem, Room, StudentGroup, Timetable,
)


@pytest.fixture
def big_problem() -> Problem:
    """Several sessions, groups, rooms and mixed durations."""
    lecturers = [Lecturer(id=f"L{i}", name=f"Lec{i}") for i in range(3)]
    groups = [
        StudentGroup(id="G1", name="G1", size=30),
        StudentGroup(id="G2", name="G2", size=80),
    ]
    rooms = [
        Room(id="R1", name="Small", capacity=40),
        Room(id="R2", name="Medium", capacity=60),
        Room(id="R3", name="Large", capacity=100),
    ]
    courses = [
        Course(id="C1", name="A", lecturer_id="L0", group_id="G1", weekly_hours=4, duration=2),
        Course(id="C2", name="B", lecturer_id="L1", group_id="G2", weekly_hours=3, duration=3),
        Course(id="C3", name="C", lecturer_id="L2", group_id="G1", weekly_hours=2, duration=1),
    ]
    sessions = [
        LectureSession(id="S1", course_id="C1", lecturer_id="L0", group_id="G1", duration=2),
        LectureSession(id="S2", course_id="C1", lecturer_id="L0", group_id="G1", duration=2),
        LectureSession(id="S3", course_id="C2", lecturer_id="L1", group_id="G2", duration=3),
        LectureSession(id="S4", course_id="C3", lecturer_id="L2", group_id="G1", duration=1),
        LectureSession(id="S5", course_id="C3", lecturer_id="L2", group_id="G1", duration=1),
    ]
    return Problem(
        lecturers=lecturers, groups=groups, rooms=rooms, courses=courses,
        sessions=sessions, days=["Mon", "Tue", "Wed", "Thu", "Fri"], slots_per_day=8,
    )


def _sig(tt):
    return tuple(
        (a.session_id, a.room_id, a.day, a.start_slot) for a in tt.assignments
    )


def _timetable(problem, seed=1):
    return create_individual(problem, random.Random(seed))


# 1. Returns a list of Timetables, never more than max_neighbors.
def test_returns_timetables_within_limit(big_problem):
    tt = _timetable(big_problem)
    result = generate_neighbors(tt, big_problem, random.Random(0), max_neighbors=10)

    assert 0 < len(result) <= 10
    assert all(isinstance(n, Timetable) for n in result)


# 2. The original timetable is not modified.
def test_original_not_modified(big_problem):
    tt = _timetable(big_problem)
    before = copy.deepcopy(tt)

    generate_neighbors(tt, big_problem, random.Random(0), max_neighbors=30)

    assert tt == before


# 3. No duplicate neighbors, and none equal to the original.
def test_no_duplicates_and_not_original(big_problem):
    tt = _timetable(big_problem)
    result = generate_neighbors(tt, big_problem, random.Random(0), max_neighbors=30)
    sigs = [tuple(sorted(_sig(n))) for n in result]

    assert len(set(sigs)) == len(sigs)
    assert tuple(sorted(_sig(tt))) not in sigs


# 4. Session IDs, count and order are preserved.
def test_structure_preserved(big_problem):
    tt = _timetable(big_problem)
    ids = [a.session_id for a in tt.assignments]

    for n in generate_neighbors(tt, big_problem, random.Random(0), max_neighbors=30):
        assert [a.session_id for a in n.assignments] == ids


# 5. Each neighbor is a small change: at most two assignments differ.
def test_neighbors_are_small_changes(big_problem):
    tt = _timetable(big_problem)

    for n in generate_neighbors(tt, big_problem, random.Random(0), max_neighbors=30):
        changed = sum(1 for x, y in zip(tt.assignments, n.assignments) if x != y)
        assert 1 <= changed <= 2


# 6. Neighbors stay inside the valid ranges (rooms exist, session fits in the day).
def test_neighbors_are_in_valid_ranges(big_problem):
    tt = _timetable(big_problem)
    room_ids = {r.id for r in big_problem.rooms}
    durations = {s.id: s.duration for s in big_problem.sessions}

    for n in generate_neighbors(tt, big_problem, random.Random(0), max_neighbors=30):
        for a in n.assignments:
            assert a.room_id in room_ids
            assert 0 <= a.day < len(big_problem.days)
            assert a.start_slot >= 0
            assert a.start_slot + durations[a.session_id] <= big_problem.slots_per_day


# 7. Same seed gives the same neighbors.
def test_reproducible(big_problem):
    tt = _timetable(big_problem)
    first = generate_neighbors(tt, big_problem, random.Random(5))
    second = generate_neighbors(tt, big_problem, random.Random(5))

    assert [_sig(n) for n in first] == [_sig(n) for n in second]


# 8. Edge cases: empty timetable, zero limit, single assignment.
def test_edge_cases(big_problem, sample_problem):
    rng = random.Random(0)

    assert generate_neighbors(Timetable(assignments=[]), big_problem, rng) == []
    assert generate_neighbors(_timetable(big_problem), big_problem, rng, max_neighbors=0) == []

    single = Timetable(assignments=_timetable(big_problem).assignments[:1])
    result = generate_neighbors(single, big_problem, rng, max_neighbors=10)
    assert all(len(n.assignments) == 1 for n in result)


# 9. Tiny problem (one room, two sessions) terminates and returns valid neighbors.
def test_tiny_problem_terminates(sample_problem):
    tt = _timetable(sample_problem)
    result = generate_neighbors(tt, sample_problem, random.Random(0), max_neighbors=20)

    assert len(result) <= 20
    assert all(len(n.assignments) == 2 for n in result)