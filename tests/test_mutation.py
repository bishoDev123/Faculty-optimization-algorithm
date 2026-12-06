# Tests GA mutation operator.
import copy
import random

from tests.utility import sample_problem
from algorithms.GA.mutation import mutate
from algorithms.GA.population import create_individual
from core.models import Assignment, Course, LectureSession, Lecturer, Problem, Room, StudentGroup, Timetable


# 1. Input timetable is never modified in place.
def test_mutate_does_not_modify_input(sample_problem):
    tt = create_individual(sample_problem, random.Random(1))
    before = copy.deepcopy(tt)

    mutate(tt, sample_problem, rng=random.Random(2), mutation_rate=1.0)
    assert tt == before


# 2. Empty timetable returns an empty timetable.
def test_mutate_empty_timetable(sample_problem):
    result = mutate(Timetable(assignments=[]), sample_problem, rng=random.Random(0), mutation_rate=1.0)
    assert result.assignments == []


# 3. Zero mutation rate makes no changes.
def test_mutate_zero_rate_no_change(sample_problem):
    tt = create_individual(sample_problem, random.Random(1))
    result = mutate(tt, sample_problem, rng=random.Random(99), mutation_rate=0.0)

    assert result == tt
    assert result is not tt


# 4. Mutated timetable preserves session IDs and keeps values within valid bounds.
def test_mutate_preserves_sessions_and_valid_bounds():
    problem = Problem(
        lecturers=[Lecturer(id="L1", name="Dr. A")],
        groups=[StudentGroup(id="G1", name="CS-1", size=30)],
        rooms=[
            Room(id="R_SMALL", name="Small", capacity=10),
            Room(id="R_FIT_1", name="Fit 1", capacity=35),
            Room(id="R_FIT_2", name="Fit 2", capacity=45),
        ],
        courses=[Course(id="C1", name="Algo", lecturer_id="L1", group_id="G1", weekly_hours=4, duration=2)],
        sessions=[
            LectureSession(id="S1", course_id="C1", lecturer_id="L1", group_id="G1", duration=2),
            LectureSession(id="S2", course_id="C1", lecturer_id="L1", group_id="G1", duration=2),
        ],
        days=["Mon", "Tue", "Wed"],
        slots_per_day=6,
    )
    tt = Timetable(
        assignments=[
            Assignment(session_id="S1", room_id="R_FIT_1", day=0, start_slot=0),
            Assignment(session_id="S2", room_id="R_FIT_2", day=1, start_slot=2),
        ]
    )

    mutated = mutate(tt, problem, rng=random.Random(42), mutation_rate=1.0)
    assert [a.session_id for a in mutated.assignments] == ["S1", "S2"]

    durations = {s.id: s.duration for s in problem.sessions}
    for a in mutated.assignments:
        assert a.room_id in {"R_FIT_1", "R_FIT_2"}
        assert 0 <= a.day < len(problem.days)
        assert 0 <= a.start_slot
        assert a.start_slot + durations[a.session_id] <= problem.slots_per_day


# 5. Same seed produces identical mutation.
def test_mutate_reproducible(sample_problem):
    tt = create_individual(sample_problem, random.Random(3))

    first = mutate(tt, sample_problem, rng=random.Random(15), mutation_rate=1.0)
    second = mutate(tt, sample_problem, rng=random.Random(15), mutation_rate=1.0)

    assert first == second
