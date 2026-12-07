# Tests GA parent selection strategies.
import random
from collections import Counter

from algorithms.GA.selection import roulette_wheel_selection
from core.models import Assignment, Timetable


def _make_population(count: int) -> list[Timetable]:
    return [
        Timetable(assignments=[Assignment(session_id=f"S{i}", room_id="R1", day=0, start_slot=0)])
        for i in range(count)
    ]


# 1. Returns exact requested number of parents.
def test_selection_returns_requested_count():
    population = _make_population(5)
    scores = {id(ind): -float(i * 10) for i, ind in enumerate(population)}
    fitness_fn = lambda ind: scores[id(ind)]

    parents = roulette_wheel_selection(population, fitness_fn, num_parents=4, rng=random.Random(42))
    assert len(parents) == 4
    assert all(p in population for p in parents)


# 2. Zero requested parents returns an empty list.
def test_selection_zero_parents():
    population = _make_population(3)
    parents = roulette_wheel_selection(population, lambda _: -1.0, num_parents=0, rng=random.Random(1))
    assert parents == []


# 3. Works cleanly when all individuals have identical fitness.
def test_selection_equal_fitness():
    population = _make_population(4)
    parents = roulette_wheel_selection(population, lambda _: -50.0, num_parents=6, rng=random.Random(3))

    assert len(parents) == 6
    assert all(p in population for p in parents)


# 4. Same RNG seed produces identical selections.
def test_selection_reproducible():
    population = _make_population(5)
    scores = {id(ind): -float(i * 5) for i, ind in enumerate(population)}
    fitness_fn = lambda ind: scores[id(ind)]

    first = roulette_wheel_selection(population, fitness_fn, num_parents=5, rng=random.Random(123))
    second = roulette_wheel_selection(population, fitness_fn, num_parents=5, rng=random.Random(123))

    assert first == second


# 5. Higher-fitness individuals are chosen more frequently than much worse ones.
def test_selection_favors_higher_fitness():
    best = Timetable(assignments=[Assignment(session_id="BEST", room_id="R1", day=0, start_slot=0)])
    worst = Timetable(assignments=[Assignment(session_id="WORST", room_id="R1", day=0, start_slot=0)])
    population = [best, worst]
    fitness_fn = lambda ind: 0.0 if ind.assignments[0].session_id == "BEST" else -100.0

    picks = roulette_wheel_selection(population, fitness_fn, num_parents=200, rng=random.Random(7))
    counts = Counter(p.assignments[0].session_id for p in picks)

    assert counts["BEST"] > counts["WORST"]
