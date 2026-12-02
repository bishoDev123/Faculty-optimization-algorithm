# Parent selection strategies for the Genetic Algorithm
import random
from typing import Callable
from core.models import Timetable

Individual = Timetable
Population = list[Individual]
FitnessFn = Callable[[Individual], float]


def roulette_wheel_selection(
    population: Population,
    fitness_fn: FitnessFn,
    num_parents: int,
    rng: random.Random | None = None,
) -> Population:
    """Select num_parents individuals using fitness-proportionate (roulette wheel) selection.

    Higher fitness gives a higher chance of being selected as a parent.
    """
    if rng is None:
        rng = random.Random()

    # 1. Compute raw fitness for all individuals
    raw_fitness = [fitness_fn(ind) for ind in population]

    # 2. Shift fitness values to be strictly positive (since project fitness is <= 0.0)
    min_fitness = min(raw_fitness)
    fitness_values = [(f - min_fitness) + 1.0 for f in raw_fitness]

    total_fitness = sum(fitness_values)
    if total_fitness == 0:
        # Avoid division by zero: if all fitness values are zero, sample uniformly
        return rng.sample(population, num_parents)

    # 3. Compute probabilities and cumulative probabilities
    probabilities = [f / total_fitness for f in fitness_values]
    cumulative: list[float] = []
    cumsum = 0.0
    for p in probabilities:
        cumsum += p
        cumulative.append(cumsum)

    # 4. Spin the roulette wheel to draw parents
    parents: Population = []
    for _ in range(num_parents):
        r = rng.random()
        for i, c in enumerate(cumulative):
            if c >= r:
                parents.append(population[i])
                break
        else:
            parents.append(population[-1])

    return parents