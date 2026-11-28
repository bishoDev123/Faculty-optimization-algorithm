# Creates and manages candidate timetables
import random
from core.models import Assignment, Problem, Timetable


def _create_random_timetable(problem: Problem, rng: random.Random) -> Timetable:
    """Create a single random timetable with valid room capacities and time bounds."""
    assignments: list[Assignment] = []
    groups_by_id = {group.id: group for group in problem.groups}
    num_days = len(problem.days)

    for session in problem.sessions:
        # 1. Filter rooms that fit the student group's size
        group = groups_by_id.get(session.group_id)
        group_size = group.size if group else 0
        valid_rooms = [room for room in problem.rooms if room.capacity >= group_size]
        chosen_room = rng.choice(valid_rooms if valid_rooms else problem.rooms)

        # 2. Pick a random day index
        chosen_day = rng.randint(0, num_days - 1)

        # 3. Pick a random start slot within daily boundaries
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
) -> list[Timetable]:
    """Generate an initial population of random candidate timetables."""
    rng = random.Random(seed)
    return [_create_random_timetable(problem, rng) for _ in range(population_size)]