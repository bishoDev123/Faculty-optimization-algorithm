import random

from algorithms.GA.population import (
    initialize_population,
    create_individual,
)

from core.models import Timetable

from tests.genetic_tests.conftest import assignment_snapshot


def test_initialize_population_returns_requested_size(problem):
    population = initialize_population(
        problem,
        population_size=10,
        seed=42,
    )

    assert len(population) == 10


def test_population_contains_timetable_objects(problem):
    population = initialize_population(problem, 5, seed=42)

    assert all(isinstance(individual, Timetable) for individual in population)


def test_each_individual_contains_all_sessions(problem):
    population = initialize_population(problem, 5, seed=42)

    expected_ids = {session.id for session in problem.sessions}

    for individual in population:
        actual_ids = [
            assignment.session_id
            for assignment in individual.assignments
        ]

        assert set(actual_ids) == expected_ids
        assert len(actual_ids) == len(expected_ids)


def test_population_uses_existing_session_ids(problem):
    population = initialize_population(problem, 5, seed=42)

    valid_session_ids = {session.id for session in problem.sessions}

    for individual in population:
        for assignment in individual.assignments:
            assert assignment.session_id in valid_session_ids


def test_population_uses_valid_room_ids(problem):
    population = initialize_population(problem, 5, seed=42)

    valid_room_ids = {room.id for room in problem.rooms}

    for individual in population:
        for assignment in individual.assignments:
            assert assignment.room_id in valid_room_ids


def test_population_respects_room_capacity(problem):
    population = initialize_population(problem, 10, seed=42)

    groups = {group.id: group for group in problem.groups}
    sessions = {session.id: session for session in problem.sessions}
    rooms = {room.id: room for room in problem.rooms}

    for individual in population:
        for assignment in individual.assignments:
            session = sessions[assignment.session_id]
            group = groups[session.group_id]
            room = rooms[assignment.room_id]

            assert room.capacity >= group.size


def test_population_respects_day_and_slot_bounds(problem):
    population = initialize_population(problem, 10, seed=42)

    for individual in population:
        for assignment in individual.assignments:
            session = next(
                s for s in problem.sessions
                if s.id == assignment.session_id
            )

            assert 0 <= assignment.day < len(problem.days)
            assert assignment.start_slot >= 0
            assert assignment.start_slot + session.duration <= problem.slots_per_day


def test_population_is_reproducible_with_same_seed(problem):
    population_a = initialize_population(problem, 5, seed=123)
    population_b = initialize_population(problem, 5, seed=123)

    for a, b in zip(population_a, population_b):
        assert assignment_snapshot(a) == assignment_snapshot(b)


def test_different_seeds_can_generate_different_populations(problem):
    population_a = initialize_population(problem, 5, seed=10)
    population_b = initialize_population(problem, 5, seed=99)

    snapshots_a = [assignment_snapshot(x) for x in population_a]
    snapshots_b = [assignment_snapshot(x) for x in population_b]

    assert snapshots_a != snapshots_b


def test_zero_population_size_returns_empty_list(problem):
    population = initialize_population(problem, 0, seed=42)

    assert population == []


def test_create_individual_returns_timetable(problem):
    individual = create_individual(problem, random.Random(42))

    assert isinstance(individual, Timetable)
    assert len(individual.assignments) == len(problem.sessions)