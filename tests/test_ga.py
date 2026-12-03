import math
import pytest

from tests.utility import sample_problem

from algorithms.GA.genetic_algorithm import run_ga
from core.fitness import calculate_fitness
from core.constraints import find_conflicts


@pytest.fixture
def ga_config():
    return {
        "population_size": 10,
        "generations": 5,
        "crossover_rate": 0.8,
        "mutation_rate": 0.1,
        "elitism_count": 2,
    }


# 1. The algorithm should return a result.
def test_run_ga_returns_result(sample_problem, ga_config):
    result = run_ga(sample_problem, config=ga_config, seed=42)

    assert result is not None


# 2. The result should identify the algorithm correctly.
def test_result_identifies_ga(sample_problem, ga_config):
    result = run_ga(sample_problem, config=ga_config, seed=42)

    assert result.algorithm == "GA"


# 3. The algorithm should produce a timetable.
def test_ga_produces_timetable(sample_problem, ga_config):
    result = run_ga(sample_problem, config=ga_config, seed=42)

    assert result.best_timetable is not None


# 4. The reported fitness should be a valid finite number.
def test_best_fitness_is_valid(sample_problem, ga_config):
    result = run_ga(sample_problem, config=ga_config, seed=42)

    assert isinstance(result.best_fitness, (int, float))
    assert math.isfinite(result.best_fitness)


# 5. The reported fitness should match the actual timetable fitness.
def test_best_fitness_matches_timetable(sample_problem, ga_config):
    result = run_ga(sample_problem, config=ga_config, seed=42)

    actual_fitness = calculate_fitness(
        result.best_timetable,
        sample_problem,
    )

    assert result.best_fitness == pytest.approx(actual_fitness)


# 6. Hard violations should match the generated timetable.
def test_hard_violations_match_timetable(sample_problem, ga_config):
    result = run_ga(sample_problem, config=ga_config, seed=42)

    actual_conflicts = find_conflicts(
        result.best_timetable,
        sample_problem,
    )

    assert result.hard_violations == actual_conflicts


# 7. The algorithm should return validation information.
def test_result_contains_validation(sample_problem, ga_config):
    result = run_ga(sample_problem, config=ga_config, seed=42)

    assert result.validation is not None


# 8. Execution time should be non-negative.
def test_execution_time_is_valid(sample_problem, ga_config):
    result = run_ga(sample_problem, config=ga_config, seed=42)

    assert result.execution_time >= 0


# 9. The algorithm should produce reproducible results with the same seed.
def test_ga_is_reproducible(sample_problem, ga_config):
    first = run_ga(sample_problem, config=ga_config, seed=42)
    second = run_ga(sample_problem, config=ga_config, seed=42)

    assert first.best_fitness == pytest.approx(second.best_fitness)
    assert first.fitness_history == second.fitness_history


# 10. The algorithm should handle zero generations.
def test_ga_handles_zero_generations(sample_problem):
    config = {
        "population_size": 10,
        "generations": 0,
        "crossover_rate": 0.8,
        "mutation_rate": 0.1,
        "elitism_count": 2,
    }

    result = run_ga(sample_problem, config=config, seed=42)

    assert result.best_timetable is not None
    assert result.generations == 0
    assert math.isfinite(result.best_fitness)