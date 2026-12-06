# Generates possible modifications to a timetable
from core.models import Assignment, Problem, Timetable

# How many random attempts we allow per requested neighbor before giving up.
# Protects against infinite loops on tiny problems with few distinct neighbors.
_ATTEMPTS_PER_NEIGHBOR = 5


class _Context:
    """Lookups built once per call so each operator stays cheap."""

    def __init__(self, problem: Problem):
        self.problem = problem
        self.sessions = {s.id: s for s in problem.sessions}
        self.group_sizes = {g.id: g.size for g in problem.groups}
        self.rooms = {r.id: r for r in problem.rooms}
        self.num_days = len(problem.days)

    def max_start_slot(self, session_id: str) -> int:
        duration = self.sessions[session_id].duration
        return max(0, self.problem.slots_per_day - duration)

    def fits_in_day(self, session_id: str, start_slot: int) -> bool:
        duration = self.sessions[session_id].duration
        return start_slot + duration <= self.problem.slots_per_day

    def room_fits(self, session_id: str, room) -> bool:
        group_id = self.sessions[session_id].group_id
        return room.capacity >= self.group_sizes.get(group_id, 0)

    def valid_rooms(self, session_id: str):
        # Same rule as the GA: rooms that fit the group, else any room.
        fitting = [r for r in self.problem.rooms if self.room_fits(session_id, r)]
        return fitting if fitting else list(self.problem.rooms)


def _signature(assignments: list[Assignment]) -> tuple:
    """Canonical, hashable form of a timetable used to detect duplicates."""
    return tuple(
        sorted((a.session_id, a.room_id, a.day, a.start_slot) for a in assignments)
    )


def _replace(a: Assignment, **changes) -> Assignment:
    """Return a new Assignment; the original object is never touched."""
    data = {
        "session_id": a.session_id,
        "room_id": a.room_id,
        "day": a.day,
        "start_slot": a.start_slot,
    }
    data.update(changes)
    return Assignment(**data)


# Each operator edits `assignments` (a fresh list copy) at one or two
# indices and returns True if it made a real change, False otherwise.

def _move_slot(assignments, ctx, rng) -> bool:
    idx = rng.randrange(len(assignments))
    old = assignments[idx]
    if old.session_id not in ctx.sessions:
        return False

    new_day = rng.randrange(ctx.num_days)
    new_start = rng.randint(0, ctx.max_start_slot(old.session_id))
    if (new_day, new_start) == (old.day, old.start_slot):
        return False

    assignments[idx] = _replace(old, day=new_day, start_slot=new_start)
    return True


def _move_room(assignments, ctx, rng) -> bool:
    idx = rng.randrange(len(assignments))
    old = assignments[idx]
    if old.session_id not in ctx.sessions:
        return False

    options = [r for r in ctx.valid_rooms(old.session_id) if r.id != old.room_id]
    if not options:
        return False

    assignments[idx] = _replace(old, room_id=rng.choice(options).id)
    return True


def _swap_slots(assignments, ctx, rng) -> bool:
    if len(assignments) < 2:
        return False
    i, j = rng.sample(range(len(assignments)), 2)
    a, b = assignments[i], assignments[j]
    if a.session_id not in ctx.sessions or b.session_id not in ctx.sessions:
        return False
    if (a.day, a.start_slot) == (b.day, b.start_slot):
        return False
    # Sessions have different durations: make sure each still fits its new slot.
    if not ctx.fits_in_day(a.session_id, b.start_slot):
        return False
    if not ctx.fits_in_day(b.session_id, a.start_slot):
        return False

    assignments[i] = _replace(a, day=b.day, start_slot=b.start_slot)
    assignments[j] = _replace(b, day=a.day, start_slot=a.start_slot)
    return True


def _swap_rooms(assignments, ctx, rng) -> bool:
    if len(assignments) < 2:
        return False
    i, j = rng.sample(range(len(assignments)), 2)
    a, b = assignments[i], assignments[j]
    if a.session_id not in ctx.sessions or b.session_id not in ctx.sessions:
        return False
    if a.room_id == b.room_id:
        return False

    room_a, room_b = ctx.rooms.get(a.room_id), ctx.rooms.get(b.room_id)
    if room_a is None or room_b is None:
        return False
    # Each group must still fit in the room it receives.
    if not ctx.room_fits(a.session_id, room_b):
        return False
    if not ctx.room_fits(b.session_id, room_a):
        return False

    assignments[i] = _replace(a, room_id=b.room_id)
    assignments[j] = _replace(b, room_id=a.room_id)
    return True


_OPERATORS = (_move_slot, _move_room, _swap_slots, _swap_rooms)


def generate_neighbors(
    timetable: Timetable,
    problem: Problem,
    rng,
    max_neighbors: int = 20
) -> list[Timetable]:
    """Return up to `max_neighbors` timetables, each one small change away.

    Every neighbor differs from `timetable` by exactly one operation
    (move slot, move room, swap slots, or swap rooms). Session IDs and the
    order of assignments are preserved, the original timetable is never
    modified, and duplicates (including the original) are not returned.
    The list may be shorter than `max_neighbors` if few distinct neighbors exist.
    """
    if max_neighbors <= 0 or not timetable.assignments:
        return []

    ctx = _Context(problem)
    seen = {_signature(timetable.assignments)}
    neighbors: list[Timetable] = []

    for _ in range(max_neighbors * _ATTEMPTS_PER_NEIGHBOR):
        if len(neighbors) >= max_neighbors:
            break

        # Shallow copy is enough: operators replace Assignment objects
        # instead of editing them, so the original is never touched.
        candidate = list(timetable.assignments)

        operator = rng.choice(_OPERATORS)
        if not operator(candidate, ctx, rng):
            continue

        sig = _signature(candidate)
        if sig in seen:
            continue

        seen.add(sig)
        neighbors.append(Timetable(assignments=candidate))

    return neighbors