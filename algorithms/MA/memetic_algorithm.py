# Main MA execution loop
import random
import time

from algorithms.GA.crossover import crossover
from algorithms.GA.genetic_algorithm import _get_param
from algorithms.GA.mutation import mutate
from algorithms.GA.population import initialize_population
from algorithms.GA.selection import roulette_wheel_selection
from algorithms.MA.local_search import STRATEGY, improve_timetable
from core.constraints import find_conflicts
from core.fitness import calculate_fitness
from core.models import Problem, Timetable
from core.problem import validate_problem_data
from core.result import OptimizationResult
from core.validator import validate_timetable


def run_ma(
    problem: Problem,
    config=None,
    seed: int | None = None
) -> OptimizationResult:
    """Run the Memetic Algorithm: a GA whose offspring are refined by local search."""
    start_time = time.perf_counter()

    # 1. Validate the input problem
    problem_check = validate_problem_data(problem)
    if not problem_check.is_valid:
        messages = "; ".join(v.message for v in problem_check.hard_violations)
        raise ValueError(f"Invalid problem: {messages}")

    # Hyperparameters (GA ones share names/defaults with run_ga)
    if seed is None:
        seed = _get_param(config, "seed", None)

    population_size: int = _get_param(config, "population_size", 50)
    generations: int = _get_param(config, "generations", 100)
    crossover_rate: float = _get_param(config, "crossover_rate", 0.8)
    mutation_rate: float = _get_param(config, "mutation_rate", 0.1)
    elitism_count: int = _get_param(config, "elitism_count", 2)
    local_search_rate: float = _get_param(config, "local_search_rate", 0.2)
    local_search_steps: int = _get_param(config, "local_search_steps", 3)

    rng = random.Random(seed)
    fitness_fn = lambda timetable: calculate_fitness(timetable, problem)

    local_search_applications = 0
    local_search_stats = {"evaluations": 0}

    def refine(child: Timetable) -> Timetable:
        """Local search is applied to a random share of the offspring."""
        nonlocal local_search_applications
        if rng.random() < local_search_rate:
            local_search_applications += 1
            return improve_timetable(
                child, problem, local_search_steps, rng, stats=local_search_stats
            )
        return child

    # 2. Initialize the population
    population = initialize_population(problem, population_size, seed=seed)

    best_timetable = population[0]
    best_fitness = float("-inf")
    fitness_history: list[float] = []
    generations_run = 0

    for _ in range(generations):
        # 3 / 8. Evaluate the population (includes last generation's refined children)
        scored_population = [(ind, fitness_fn(ind)) for ind in population]
        scored_population.sort(key=lambda item: item[1], reverse=True)

        # 10. Track the best timetable and fitness history
        current_best_ind, current_best_fit = scored_population[0]
        if current_best_fit > best_fitness:
            best_fitness = current_best_fit
            best_timetable = Timetable(assignments=list(current_best_ind.assignments))

        fitness_history.append(best_fitness)
        generations_run += 1

        # 11. Stop early once the ideal fitness (0.0) is reached
        if best_fitness >= 0.0:
            break

        # 9. Next generation: elitism first, then offspring
        next_population: list[Timetable] = [
            Timetable(assignments=list(ind.assignments))
            for ind, _ in scored_population[:elitism_count]
        ]

        while len(next_population) < population_size:
            # 4. Select parents
            parent_a, parent_b = roulette_wheel_selection(
                population, fitness_fn, num_parents=2, rng=rng
            )

            # 5. Crossover
            if rng.random() < crossover_rate:
                child_1, child_2 = crossover(parent_a, parent_b, rng=rng)
            else:
                child_1 = Timetable(assignments=list(parent_a.assignments))
                child_2 = Timetable(assignments=list(parent_b.assignments))

            # 6. Mutation, 7. Local search
            next_population.append(
                refine(mutate(child_1, problem, rng=rng, mutation_rate=mutation_rate))
            )
            if len(next_population) < population_size:
                next_population.append(
                    refine(mutate(child_2, problem, rng=rng, mutation_rate=mutation_rate))
                )

        population = next_population

    # Final check on the last generation (also covers generations = 0)
    for ind in population:
        fit = fitness_fn(ind)
        if fit > best_fitness:
            best_fitness = fit
            best_timetable = Timetable(assignments=list(ind.assignments))

    # 12. Validate the final best timetable
    execution_time = time.perf_counter() - start_time
    validation = validate_timetable(best_timetable, problem)
    hard_violations = find_conflicts(best_timetable, problem)

    # 13. Return the shared result object
    return OptimizationResult(
        algorithm="MA",
        best_timetable=best_timetable,
        best_fitness=best_fitness,
        hard_violations=hard_violations,
        execution_time=execution_time,
        fitness_history=fitness_history,
        generations=generations_run,
        validation=validation,
        metadata={
            "population_size": population_size,
            "generations": generations,
            "crossover_rate": crossover_rate,
            "mutation_rate": mutation_rate,
            "elitism_count": elitism_count,
            "local_search_rate": local_search_rate,
            "local_search_strategy": STRATEGY,
            "local_search_budget": local_search_steps,  # max steps per application
            "local_search_applications": local_search_applications,
            "local_search_evaluations": local_search_stats["evaluations"],
            "seed": seed,
        },
    )