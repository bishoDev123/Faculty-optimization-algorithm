# Main GA execution loop
import random
import time
from typing import Any

from algorithms.GA.crossover import crossover
from algorithms.GA.mutation import mutate
from algorithms.GA.population import initialize_population
from algorithms.GA.selection import roulette_wheel_selection
from core.constraints import find_conflicts
from core.fitness import calculate_fitness
from core.models import Problem, Timetable
from core.result import OptimizationResult
from core.validator import validate_timetable


def _get_param(config: Any, name: str, default: Any) -> Any:
    """Safely read a parameter from a dict or config object, falling back to default."""
    if config is None:
        return default
    if isinstance(config, dict):
        return config.get(name, default)
    return getattr(config, name, default)


def run_ga(
    problem: Problem,
    config=None,
    seed: int | None = None,
) -> OptimizationResult:
    """Run the Genetic Algorithm to optimize the faculty timetable."""
    start_time = time.perf_counter()

    # 1. Read hyperparameters from config (or use sensible defaults)
    if seed is None:
        seed = _get_param(config, "seed", None)

    population_size: int = _get_param(config, "population_size", 50)
    generations: int = _get_param(config, "generations", 100)
    crossover_rate: float = _get_param(config, "crossover_rate", 0.8)
    mutation_rate: float = _get_param(config, "mutation_rate", 0.1)
    elitism_count: int = _get_param(config, "elitism_count", 2)

    rng = random.Random(seed)
    fitness_fn = lambda timetable: calculate_fitness(timetable, problem)

    # 2. Initialize the starting population (Generation 0)
    population = initialize_population(problem, population_size, seed=seed)

    best_timetable = population[0]
    best_fitness = float("-inf")
    fitness_history: list[float] = []

    # 3. Main evolution loop
    for _ in range(generations):
        # Evaluate fitness for every timetable in the current population
        scored_population = [(ind, fitness_fn(ind)) for ind in population]
        # Sort from highest fitness (closest to 0) to lowest
        scored_population.sort(key=lambda item: item[1], reverse=True)

        current_best_ind, current_best_fit = scored_population[0]
        if current_best_fit > best_fitness:
            best_fitness = current_best_fit
            best_timetable = Timetable(assignments=list(current_best_ind.assignments))

        fitness_history.append(best_fitness)

        # Elitism: copy the top individuals directly to the next generation
        next_population: list[Timetable] = [
            Timetable(assignments=list(ind.assignments))
            for ind, _ in scored_population[:elitism_count]
        ]

        # Generate the rest of the next generation using selection, crossover, and mutation
        while len(next_population) < population_size:
            parents = roulette_wheel_selection(
                population, fitness_fn, num_parents=2, rng=rng
            )
            parent_a, parent_b = parents[0], parents[1]

            if rng.random() < crossover_rate:
                child_1, child_2 = crossover(parent_a, parent_b, rng=rng)
            else:
                child_1 = Timetable(assignments=list(parent_a.assignments))
                child_2 = Timetable(assignments=list(parent_b.assignments))

            child_1 = mutate(child_1, problem, rng=rng, mutation_rate=mutation_rate)
            next_population.append(child_1)

            if len(next_population) < population_size:
                child_2 = mutate(child_2, problem, rng=rng, mutation_rate=mutation_rate)
                next_population.append(child_2)

        population = next_population

    # 4. Final check on the last generation
    for ind in population:
        fit = fitness_fn(ind)
        if fit > best_fitness:
            best_fitness = fit
            best_timetable = Timetable(assignments=list(ind.assignments))

    execution_time = time.perf_counter() - start_time
    validation = validate_timetable(best_timetable, problem)
    hard_violations = find_conflicts(best_timetable, problem)

    # 5. Return the shared OptimizationResult object
    return OptimizationResult(
        algorithm="GA",
        best_timetable=best_timetable,
        best_fitness=best_fitness,
        hard_violations=hard_violations,
        execution_time=execution_time,
        fitness_history=fitness_history,
        generations=generations,
        validation=validation,
        metadata={
            "population_size": population_size,
            "generations": generations,
            "crossover_rate": crossover_rate,
            "mutation_rate": mutation_rate,
            "elitism_count": elitism_count,
            "seed": seed,
        },
    )