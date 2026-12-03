import random

import pytest

from algorithms.GA.crossover import crossover
from core.models import Timetable

from tests.genetic_tests.conftest import assignment_snapshot


def test_crossover_returns_two_children(timetable, second_timetable):
    child_a, child_b = crossover(
        timetable,
        second_timetable,
        rng=random.Random(42),
    )

    assert isinstance(child_a, Timetable)
    assert isinstance(child_b, Timetable)


def test_crossover_preserves_number_of_assignments(
    timetable,
    second_timetable,
):
    child_a, child_b = crossover(
        timetable,
        second_timetable,
        rng=random.Random(42),
    )

    assert len(child_a.assignments) == len(timetable.assignments)
    assert len(child_b.assignments) == len(timetable.assignments)


def test_crossover_preserves_session_ids(
    timetable,
    second_timetable,
):
    child_a, child_b = crossover(
        timetable,
        second_timetable,
        rng=random.Random(42),
    )

    expected_ids = {
        assignment.session_id
        for assignment in timetable.assignments
    }

    for child in (child_a, child_b):
        actual_ids = [
            assignment.session_id
            for assignment in child.assignments
        ]

        assert set(actual_ids) == expected_ids
        assert len(actual_ids) == len(expected_ids)


def test_crossover_uses_genes_from_both_parents(
    timetable,
    second_timetable,
):
    child_a, child_b = crossover(
        timetable,
        second_timetable,
        rng=random.Random(42),
    )

    parent_a_genes = {
        tuple(vars(a).values())
        for a in timetable.assignments
    }

    parent_b_genes = {
        tuple(vars(a).values())
        for a in second_timetable.assignments
    }

    child_a_genes = {
        tuple(vars(a).values())
        for a in child_a.assignments
    }

    child_b_genes = {
        tuple(vars(a).values())
        for a in child_b.assignments
    }

    assert child_a_genes.issubset(parent_a_genes | parent_b_genes)
    assert child_b_genes.issubset(parent_a_genes | parent_b_genes)

    assert child_a_genes & parent_a_genes
    assert child_a_genes & parent_b_genes


def test_crossover_does_not_modify_parents(
    timetable,
    second_timetable,
):
    before_a = assignment_snapshot(timetable)
    before_b = assignment_snapshot(second_timetable)

    crossover(
        timetable,
        second_timetable,
        rng=random.Random(42),
    )

    assert assignment_snapshot(timetable) == before_a
    assert assignment_snapshot(second_timetable) == before_b


def test_crossover_children_have_independent_assignment_lists(
    timetable,
    second_timetable,
):
    child_a, child_b = crossover(
        timetable,
        second_timetable,
        rng=random.Random(42),
    )

    assert child_a.assignments is not child_b.assignments
    assert child_a.assignments is not timetable.assignments
    assert child_b.assignments is not second_timetable.assignments


def test_crossover_handles_single_assignment():
    from core.models import Assignment

    parent_a = Timetable([
        Assignment(1, 1, 0, 0)
    ])

    parent_b = Timetable([
        Assignment(1, 2, 1, 2)
    ])

    child_a, child_b = crossover(
        parent_a,
        parent_b,
        rng=random.Random(42),
    )

    assert len(child_a.assignments) == 1
    assert len(child_b.assignments) == 1


def test_crossover_handles_empty_timetables():
    parent_a = Timetable(assignments=[])
    parent_b = Timetable(assignments=[])

    child_a, child_b = crossover(
        parent_a,
        parent_b,
        rng=random.Random(42),
    )

    assert child_a.assignments == []
    assert child_b.assignments == []


def test_crossover_rejects_different_assignment_counts(
    timetable,
):
    from core.models import Assignment

    parent_b = Timetable([
        Assignment(1, 1, 0, 0),
        Assignment(2, 2, 0, 1),
    ])

    with pytest.raises(ValueError):
        crossover(
            timetable,
            parent_b,
            rng=random.Random(42),
        )