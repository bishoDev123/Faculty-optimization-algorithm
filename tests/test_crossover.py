# Tests GA crossover operator.
import copy
import random
import pytest

from algorithms.GA.crossover import crossover
from core.models import Assignment, Timetable


def _make_parent(room_prefix: str, reverse: bool = False) -> Timetable:
    assignments = [
        Assignment(session_id="S1", room_id=f"{room_prefix}1", day=0, start_slot=0),
        Assignment(session_id="S2", room_id=f"{room_prefix}2", day=1, start_slot=1),
        Assignment(session_id="S3", room_id=f"{room_prefix}3", day=2, start_slot=2),
        Assignment(session_id="S4", room_id=f"{room_prefix}4", day=3, start_slot=3),
    ]
    if reverse:
        assignments.reverse()
    return Timetable(assignments=assignments)


# 1. Crossover returns two Timetable children of equal length without modifying parents.
def test_crossover_preserves_parents_and_length():
    parent_a = _make_parent("A")
    parent_b = _make_parent("B")
    before_a = copy.deepcopy(parent_a)
    before_b = copy.deepcopy(parent_b)

    child_1, child_2 = crossover(parent_a, parent_b, rng=random.Random(10))

    assert isinstance(child_1, Timetable)
    assert isinstance(child_2, Timetable)
    assert len(child_1.assignments) == len(parent_a.assignments)
    assert len(child_2.assignments) == len(parent_b.assignments)
    assert parent_a == before_a
    assert parent_b == before_b


# 2. Aligns parent_b by session_id so children never get duplicate or missing sessions.
def test_crossover_aligns_sessions_and_prevents_duplicates():
    parent_a = _make_parent("A", reverse=False)
    parent_b = _make_parent("B", reverse=True)

    child_1, child_2 = crossover(parent_a, parent_b, rng=random.Random(5))
    expected_ids = [a.session_id for a in parent_a.assignments]

    assert [a.session_id for a in child_1.assignments] == expected_ids
    assert [a.session_id for a in child_2.assignments] == expected_ids


# 3. Same seed yields identical offspring.
def test_crossover_reproducible():
    parent_a = _make_parent("A")
    parent_b = _make_parent("B")

    c1_a, c2_a = crossover(parent_a, parent_b, rng=random.Random(42))
    c1_b, c2_b = crossover(parent_a, parent_b, rng=random.Random(42))

    assert c1_a == c1_b
    assert c2_a == c2_b


# 4. Short parents (length 0 or 1) return independent clones.
@pytest.mark.parametrize("length", [0, 1])
def test_crossover_short_parents_clone(length):
    parent_a = Timetable(assignments=_make_parent("A").assignments[:length])
    parent_b = Timetable(assignments=_make_parent("B").assignments[:length])

    child_1, child_2 = crossover(parent_a, parent_b, rng=random.Random(1))

    assert child_1 == parent_a
    assert child_2 == parent_b
    assert child_1 is not parent_a
    assert child_2 is not parent_b


# 5. Mismatched parent lengths raise ValueError.
def test_crossover_mismatched_length_raises():
    parent_a = _make_parent("A")
    parent_b = Timetable(assignments=_make_parent("B").assignments[:2])

    with pytest.raises(ValueError, match="same length"):
        crossover(parent_a, parent_b, rng=random.Random(1))
