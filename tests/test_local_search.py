import copy
import random

from tests.utility import sample_problem
from algorithms.GA.population import create_individual
from algorithms.MA.local_search import improve_timetable
from core.fitness import calculate_fitness


def _start(problem):
    return create_individual(problem, random.Random(1))


# 1. The result is never worse than the input.
def test_never_worse(sample_problem):
    tt = _start(sample_problem)
    result = improve_timetable(tt, sample_problem, 20, random.Random(0))

    assert calculate_fitness(result, sample_problem) >= calculate_fitness(tt, sample_problem)


# 2. The input timetable is not modified.
def test_input_not_modified(sample_problem):
    tt = _start(sample_problem)
    before = copy.deepcopy(tt)
    improve_timetable(tt, sample_problem, 20, random.Random(0))

    assert tt == before


# 3. Zero steps returns the same timetable.
def test_zero_steps(sample_problem):
    tt = _start(sample_problem)

    assert improve_timetable(tt, sample_problem, 0, random.Random(0)) == tt


# 4. Session IDs are preserved.
def test_structure_preserved(sample_problem):
    tt = _start(sample_problem)
    result = improve_timetable(tt, sample_problem, 20, random.Random(0))

    assert [a.session_id for a in result.assignments] == [a.session_id for a in tt.assignments]


# 5. The optional stats dict counts evaluations (at least the starting one).
def test_stats_counts_evaluations(sample_problem):
    stats = {}
    improve_timetable(_start(sample_problem), sample_problem, 3, random.Random(0), stats=stats)

    assert stats["evaluations"] >= 1