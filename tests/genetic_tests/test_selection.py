import random
from collections import Counter

from algorithms.GA.selection import roulette_wheel_selection

from tests.genetic_tests.conftest import assignment_snapshot


def test_selection_returns_requested_number_of_parents(
    timetable,
    second_timetable,
):
    population = [timetable, second_timetable]

    parents = roulette_wheel_selection(
        population,
        fitness_fn=lambda x: -10.0,
        num_parents=2,
        rng=random.Random(42),
    )

    assert len(parents) == 2


def test_selection_returns_individuals_from_population(
    timetable,
    second_timetable,
):
    population = [timetable, second_timetable]

    parents = roulette_wheel_selection(
        population,
        fitness_fn=lambda x: -10.0,
        num_parents=2,
        rng=random.Random(42),
    )

    assert all(parent in population for parent in parents)


def test_selection_prefers_higher_fitness(
    timetable,
    second_timetable,
):
    population = [timetable, second_timetable]

    def fitness(individual):
        if individual is timetable:
            return -100.0
        return -1.0

    counts = Counter()

    rng = random.Random(42)

    for _ in range(2000):
        parents = roulette_wheel_selection(
            population,
            fitness_fn=fitness,
            num_parents=1,
            rng=rng,
        )

        counts[id(parents[0])] += 1

    assert counts[id(second_timetable)] > counts[id(timetable)]


def test_selection_does_not_modify_population(
    timetable,
    second_timetable,
):
    population = [timetable, second_timetable]

    before = [
        assignment_snapshot(individual)
        for individual in population
    ]

    roulette_wheel_selection(
        population,
        fitness_fn=lambda x: -10.0,
        num_parents=2,
        rng=random.Random(42),
    )

    after = [
        assignment_snapshot(individual)
        for individual in population
    ]

    assert before == after


def test_selection_is_reproducible(
    timetable,
    second_timetable,
):
    population = [timetable, second_timetable]

    fitness = lambda x: -10.0 if x is timetable else -1.0

    parents_a = roulette_wheel_selection(
        population, fitness, 2, random.Random(42)
    )

    parents_b = roulette_wheel_selection(
        population, fitness, 2, random.Random(42)
    )

    assert parents_a == parents_b


def test_selection_handles_one_parent_request(timetable):
    parents = roulette_wheel_selection(
        [timetable],
        fitness_fn=lambda x: -1.0,
        num_parents=1,
        rng=random.Random(42),
    )

    assert len(parents) == 1
    assert parents[0] is timetable


def test_selection_handles_single_individual_when_two_parents_requested(
    timetable,
):
    """A single-individual population should not crash during selection."""

    parents = roulette_wheel_selection(
        [timetable],
        fitness_fn=lambda x: -1.0,
        num_parents=2,
        rng=random.Random(42),
    )

    assert len(parents) == 2
    assert all(parent is timetable for parent in parents)


def test_selection_handles_equal_fitness(
    timetable,
    second_timetable,
):
    population = [timetable, second_timetable]

    parents = roulette_wheel_selection(
        population,
        fitness_fn=lambda x: 0.0,
        num_parents=2,
        rng=random.Random(42),
    )

    assert len(parents) == 2
    assert all(parent in population for parent in parents)