# Improves individual candidate timetables
from algorithms.MA.neighborhood import generate_neighbors
from core.fitness import calculate_fitness
from core.models import Problem, Timetable

STRATEGY = "hill_climbing_best_improvement"


def improve_timetable(
    timetable: Timetable,
    problem: Problem,
    max_steps: int,
    rng,
    stats: dict | None = None
) -> Timetable:
    """Hill climbing: repeatedly move to the best neighbor while it improves fitness.

    If a `stats` dict is given, the number of fitness evaluations used is
    added to stats["evaluations"]. Callers that don't need it can omit it.
    """
    best = timetable
    best_fitness = calculate_fitness(best, problem)
    evaluations = 1

    for _ in range(max_steps):
        neighbors = generate_neighbors(best, problem, rng)
        if not neighbors:
            break

        scored = [(calculate_fitness(n, problem), n) for n in neighbors]
        evaluations += len(scored)
        candidate_fitness, candidate = max(scored, key=lambda item: item[0])

        if candidate_fitness <= best_fitness:
            break  # local optimum: no neighbor is better

        best, best_fitness = candidate, candidate_fitness

    if stats is not None:
        stats["evaluations"] = stats.get("evaluations", 0) + evaluations

    return best