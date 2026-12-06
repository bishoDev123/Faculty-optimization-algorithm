# Tests GA population creation and initialization.
import random

from tests.utility import sample_problem
from algorithms.GA.population import create_individual, initialize_population
from core.models import Course, LectureSession, Lecturer, Problem, Room, StudentGroup, Timetable


# 1. create_individual returns a Timetable covering all sessions in order.
def test_create_individual_covers_all_sessions(sample_problem):
    ind = create_individual(sample_problem, random.Random(42))

    assert isinstance(ind, Timetable)
    assert [a.session_id for a in ind.assignments] == [s.id for s in sample_problem.sessions]


# 2. Assigned rooms, days, and slots stay within valid problem bounds.
def test_create_individual_within_valid_bounds(sample_problem):
    room_ids = {r.id for r in sample_problem.rooms}
    durations = {s.id: s.duration for s in sample_problem.sessions}
    ind = create_individual(sample_problem, random.Random(7))

    for a in ind.assignments:
        assert a.room_id in room_ids
        assert 0 <= a.day < len(sample_problem.days)
        assert a.start_slot >= 0
        assert a.start_slot + durations[a.session_id] <= sample_problem.slots_per_day


# 3. create_individual prefers rooms whose capacity fits the student group.
def test_create_individual_prefers_fitting_rooms():
    problem = Problem(
        lecturers=[Lecturer(id="L1", name="Dr. A")],
        groups=[StudentGroup(id="G1", name="Large Group", size=50)],
        rooms=[
            Room(id="R_SMALL", name="Small", capacity=20),
            Room(id="R_BIG", name="Big", capacity=60),
        ],
        courses=[Course(id="C1", name="AI", lecturer_id="L1", group_id="G1", weekly_hours=2, duration=1)],
        sessions=[
            LectureSession(id="S1", course_id="C1", lecturer_id="L1", group_id="G1", duration=1),
            LectureSession(id="S2", course_id="C1", lecturer_id="L1", group_id="G1", duration=1),
        ],
        days=["Mon", "Tue"],
        slots_per_day=4,
    )

    ind = create_individual(problem, random.Random(0))
    assert all(a.room_id == "R_BIG" for a in ind.assignments)


# 4. Falls back to any room when no room is large enough for the group.
def test_create_individual_fallback_when_no_room_fits():
    problem = Problem(
        lecturers=[Lecturer(id="L1", name="Dr. A")],
        groups=[StudentGroup(id="G1", name="Huge Group", size=100)],
        rooms=[Room(id="R1", name="Small", capacity=30)],
        courses=[Course(id="C1", name="AI", lecturer_id="L1", group_id="G1", weekly_hours=1, duration=1)],
        sessions=[LectureSession(id="S1", course_id="C1", lecturer_id="L1", group_id="G1", duration=1)],
        days=["Mon"],
        slots_per_day=4,
    )

    ind = create_individual(problem, random.Random(0))
    assert len(ind.assignments) == 1
    assert ind.assignments[0].room_id == "R1"


# 5. initialize_population returns requested size and handles zero.
def test_initialize_population_size(sample_problem):
    pop = initialize_population(sample_problem, population_size=6, seed=1)
    assert len(pop) == 6
    assert all(isinstance(ind, Timetable) for ind in pop)

    assert initialize_population(sample_problem, population_size=0, seed=1) == []


# 6. initialize_population is reproducible with the same seed.
def test_initialize_population_reproducible(sample_problem):
    pop_a = initialize_population(sample_problem, population_size=5, seed=99)
    pop_b = initialize_population(sample_problem, population_size=5, seed=99)

    assert pop_a == pop_b
