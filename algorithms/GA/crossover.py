# Combines two parent timetables
import random
from core.models import Timetable

Individual = Timetable


def crossover(
    parent_a: Individual,
    parent_b: Individual,
    rng: random.Random | None = None,
) -> tuple[Individual, Individual]:
    """One-point crossover for timetable representation."""
    if rng is None:
        rng = random.Random()

    assignments_a = parent_a.assignments
    # Align parent_b assignments to match parent_a's session order to prevent duplicates
    b_by_session = {a.session_id: a for a in parent_b.assignments}
    assignments_b = [
        b_by_session.get(a.session_id, parent_b.assignments[i])
        for i, a in enumerate(assignments_a)
    ] if len(assignments_a) == len(parent_b.assignments) else parent_b.assignments

    if len(assignments_a) != len(assignments_b):
        raise ValueError("Parents must have same length")

    length = len(assignments_a)
    if length < 2:
        # Nothing to crossover, just clone
        return (
            Timetable(assignments=list(assignments_a)),
            Timetable(assignments=list(assignments_b)),
        )

    # Choose a crossover point that is not at the very ends
    point = rng.randint(1, length - 1)
    child1_assignments = assignments_a[:point] + assignments_b[point:]
    child2_assignments = assignments_b[:point] + assignments_a[point:]

    return (
        Timetable(assignments=child1_assignments),
        Timetable(assignments=child2_assignments),
    )