# Tests MA execution and output.
import math
import pytest

from tests.utility import sample_problem

from algorithms.MA.memetic_algorithm import run_ma
from core.fitness import calculate_fitness
from core.constraints import find_conflicts


@pytest.fixture
def ma_config():
    return {
        "population_size": 10,
        "generations": 5,
        "crossover_rate": 0.8,
        "mutation_rate": 0.1,
        "elitism_count": 2,
        "local_search_rate": 0.5,
        "local_search_steps": 2,
    }


# 1. The result identifies the algorithm and contains a timetable.
def test_result_is_ma(sample_problem, ma_config):
    result = run_ma(sample_problem, config=ma_config, seed=42)

    assert result.algorithm == "MA"
    assert result.best_timetable is not None


# 2. The reported fitness is finite and matches the actual timetable fitness.
def test_best_fitness_matches_timetable(sample_problem, ma_config):
    result = run_ma(sample_problem, config=ma_config, seed=42)

    assert math.isfinite(result.best_fitness)
    assert result.best_fitness == pytest.approx(
        calculate_fitness(result.best_timetable, sample_problem)
    )


# 3. Hard violations and validation match the generated timetable.
def test_violations_and_validation(sample_problem, ma_config):
    result = run_ma(sample_problem, config=ma_config, seed=42)

    assert result.hard_violations == find_conflicts(result.best_timetable, sample_problem)
    assert result.validation is not None


# 4. Fitness history is recorded and never decreases.
def test_fitness_history_never_decreases(sample_problem, ma_config):
    result = run_ma(sample_problem, config=ma_config, seed=42)

    assert 0 < len(result.fitness_history) <= ma_config["generations"]
    assert result.fitness_history == sorted(result.fitness_history)


# 5. Same seed gives the same result.
def test_ma_is_reproducible(sample_problem, ma_config):
    first = run_ma(sample_problem, config=ma_config, seed=42)
    second = run_ma(sample_problem, config=ma_config, seed=42)

    assert first.best_fitness == pytest.approx(second.best_fitness)
    assert first.fitness_history == second.fitness_history


# 6. Zero generations still returns a valid result.
def test_ma_handles_zero_generations(sample_problem, ma_config):
    ma_config["generations"] = 0
    result = run_ma(sample_problem, config=ma_config, seed=42)

    assert result.best_timetable is not None
    assert result.generations == 0
    assert math.isfinite(result.best_fitness)


# 7. Local search is actually applied when its rate is 1.0.
def test_local_search_is_used(sample_problem, ma_config):
    ma_config["local_search_rate"] = 1.0
    result = run_ma(sample_problem, config=ma_config, seed=42)

    assert result.metadata["local_search_applications"] > 0


# 8. An invalid problem is rejected before the algorithm runs.
def test_invalid_problem_raises(sample_problem, ma_config):
    sample_problem.days = []

    with pytest.raises(ValueError):
        run_ma(sample_problem, config=ma_config, seed=42)


# 9. MA-specific information is recorded in metadata.
def test_local_search_metadata(sample_problem, ma_config):
    ma_config["local_search_rate"] = 1.0
    meta = run_ma(sample_problem, config=ma_config, seed=42).metadata

    assert meta["local_search_strategy"] == "hill_climbing_best_improvement"
    assert meta["local_search_budget"] == ma_config["local_search_steps"]
    assert meta["local_search_applications"] > 0
    # every application costs at least one evaluation (the starting fitness)
    assert meta["local_search_evaluations"] >= meta["local_search_applications"]


# 10. With local search off, the counters are zero.
def test_no_local_search_counters_are_zero(sample_problem, ma_config):
    ma_config["local_search_rate"] = 0.0
    meta = run_ma(sample_problem, config=ma_config, seed=42).metadata

    assert meta["local_search_applications"] == 0
    assert meta["local_search_evaluations"] == 0