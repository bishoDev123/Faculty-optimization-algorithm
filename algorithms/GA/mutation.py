# Randomly changes timetable assignments
import random
from core.models import Assignment, Problem, Timetable

Individual = Timetable


def mutate(
    timetable: Individual,
    problem: Problem,
    rng: random.Random | None = None,
    mutation_rate: float = 0.1,
) -> Individual:
    """Mutate a timetable with probability 'mutation_rate'.

    Pick one random position and replace its assignment with a new valid random value.
    """
    if rng is None:
        rng = random.Random()

    new_assignments = list(timetable.assignments)
    if not new_assignments:
        return Timetable(assignments=new_assignments)

    if rng.random() < mutation_rate:
        # 1. Pick a random gene (assignment) index
        idx = rng.randrange(len(new_assignments))
        old_assignment = new_assignments[idx]

        # 2. Look up the session and group to pick a valid new room, day, and slot
        sessions_by_id = {s.id: s for s in problem.sessions}
        groups_by_id = {g.id: g for g in problem.groups}
        session = sessions_by_id.get(old_assignment.session_id)

        if session is not None:
            group = groups_by_id.get(session.group_id)
            group_size = group.size if group else 0
            valid_rooms = [r for r in problem.rooms if r.capacity >= group_size]
            chosen_room = rng.choice(valid_rooms if valid_rooms else problem.rooms)

            chosen_day = rng.randint(0, len(problem.days) - 1)
            max_start_slot = max(0, problem.slots_per_day - session.duration)
            chosen_slot = rng.randint(0, max_start_slot)

            # 3. Replace the old assignment with the mutated one
            new_assignments[idx] = Assignment(
                session_id=session.id,
                room_id=chosen_room.id,
                day=chosen_day,
                start_slot=chosen_slot,
            )

    return Timetable(assignments=new_assignments)