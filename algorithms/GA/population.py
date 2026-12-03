# Creates and manages candidate timetables
import random
from core.models import Assignment, Problem, Timetable

Individual = Timetable
Population = list[Individual]


def create_individual(problem: Problem, rng: random.Random) -> Individual:
    """Create an individual timetable represented as a list of session assignments.

    Each gene (Assignment) gets a valid random room, day, and start slot.
    """
    assignments: list[Assignment] = []
    groups_by_id = {group.id: group for group in problem.groups}
    num_days = len(problem.days)

    for session in problem.sessions:
        group = groups_by_id.get(session.group_id)
        group_size = group.size if group else 0
        valid_rooms = [room for room in problem.rooms if room.capacity >= group_size]
        chosen_room = rng.choice(valid_rooms if valid_rooms else problem.rooms)

        chosen_day = rng.randint(0, num_days - 1)
        max_start_slot = max(0, problem.slots_per_day - session.duration)
        chosen_slot = rng.randint(0, max_start_slot)

        assignments.append(
            Assignment(
                session_id=session.id,
                room_id=chosen_room.id,
                day=chosen_day,
                start_slot=chosen_slot,
            )
        )

    return Timetable(assignments=assignments)


def initialize_population(
    problem: Problem,
    population_size: int,
    seed: int | None = None
) -> Population:
    """Create an initial population of candidate timetables.

    Each individual is created using create_individual.
    """
    rng = random.Random(seed)
    return [create_individual(problem, rng) for _ in range(population_size)]