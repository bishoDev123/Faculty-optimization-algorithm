import random

import pytest

from algorithms.GA.genetic_algorithm import run_ga
from core.models import Timetable
from core.fitness import calculate_fitness
from core.constraints import find_conflicts
from core.validator import validate_timetable
from core.result import OptimizationResult

from tests.genetic_tests.conftest import assignment_snapshot


@pytest.fixture
def ga_config():
    return {
        "population_size": 8,
        "generations": 5,
        "crossover_rate": 0.8,
        "mutation_rate": 0.1,
        "elitism_count": 2,
    }


def test_run_ga_returns_optimization_result(problem, ga_config):
    result = run_ga(problem, config=ga_config, seed=42)

    assert isinstance(result, OptimizationResult)


def test_run_ga_returns_timetable(problem, ga_config):
    result = run_ga(problem, config=ga_config, seed=42)

    assert isinstance(result.best_timetable, Timetable)


def test_run_ga_records_best_fitness(problem, ga_config):
    result = run_ga(problem, config=ga_config, seed=42)

    assert isinstance(result.best_fitness, (int, float))


def test_run_ga_records_fitness_history(problem, ga_config):
    result = run_ga(problem, config=ga_config, seed=42)

    assert isinstance(result.fitness_history, list)
    assert len(result.fitness_history) == ga_config["generations"]


def test_fitness_history_is_best_so_far(problem, ga_config):
    result = run_ga(problem, config=ga_config, seed=42)

    for previous, current in zip(
        result.fitness_history,
        result.fitness_history[1:],
    ):
        assert current >= previous


def test_final_best_fitness_matches_shared_evaluator(problem, ga_config):
    result = run_ga(problem, config=ga_config, seed=42)

    expected_fitness = calculate_fitness(
        result.best_timetable,
        problem,
    )

    assert result.best_fitness == pytest.approx(expected_fitness)


def test_final_timetable_is_validated(problem, ga_config):
    result = run_ga(problem, config=ga_config, seed=42)

    expected_validation = validate_timetable(
        result.best_timetable,
        problem,
    )

    assert result.validation == expected_validation


def test_final_hard_violations_match_shared_constraints(
    problem,
    ga_config,
):
    result = run_ga(problem, config=ga_config, seed=42)

    expected_violations = find_conflicts(
        result.best_timetable,
        problem,
    )

    assert result.hard_violations == expected_violations


def test_run_ga_records_execution_time(problem, ga_config):
    result = run_ga(problem, config=ga_config, seed=42)

    assert result.execution_time >= 0


def test_run_ga_records_generation_count(problem, ga_config):
    result = run_ga(problem, config=ga_config, seed=42)

    assert result.generations == ga_config["generations"]


def test_run_ga_records_algorithm_name(problem, ga_config):
    result = run_ga(problem, config=ga_config, seed=42)

    assert result.algorithm == "GA"


def test_run_ga_records_configuration_metadata(problem, ga_config):
    result = run_ga(problem, config=ga_config, seed=42)

    assert result.metadata["population_size"] == 8
    assert result.metadata["generations"] == 5
    assert result.metadata["crossover_rate"] == 0.8
    assert result.metadata["mutation_rate"] == 0.1
    assert result.metadata["elitism_count"] == 2
    assert result.metadata["seed"] == 42


def test_run_ga_is_reproducible_with_same_seed(problem, ga_config):
    result_a = run_ga(problem, config=ga_config, seed=123)
    result_b = run_ga(problem, config=ga_config, seed=123)

    assert assignment_snapshot(result_a.best_timetable) == (
        assignment_snapshot(result_b.best_timetable)
    )

    assert result_a.best_fitness == pytest.approx(
        result_b.best_fitness
    )

    assert result_a.fitness_history == result_b.fitness_history


def test_run_ga_accepts_configuration_dictionary(problem, ga_config):
    result = run_ga(
        problem,
        config=ga_config,
        seed=42,
    )

    assert result.generations == 5


def test_run_ga_accepts_default_configuration(problem):
    result = run_ga(problem, seed=42)

    assert isinstance(result, OptimizationResult)
    assert result.best_timetable is not None


def test_run_ga_handles_zero_generations(problem):
    config = {
        "population_size": 5,
        "generations": 0,
        "crossover_rate": 0.8,
        "mutation_rate": 0.1,
        "elitism_count": 1,
    }

    result = run_ga(problem, config=config, seed=42)

    assert isinstance(result, OptimizationResult)
    assert result.generations == 0
    assert result.best_timetable is not None
    assert isinstance(result.best_fitness, (int, float))


def test_run_ga_does_not_modify_problem(problem, ga_config):
    original_days = list(problem.days)
    original_sessions = [
        (s.id, s.group_id, s.duration)
        for s in problem.sessions
    ]

    run_ga(problem, config=ga_config, seed=42)

    assert problem.days == original_days
    assert [
        (s.id, s.group_id, s.duration)
        for s in problem.sessions
    ] == original_sessions


def test_run_ga_returns_same_result_for_same_configuration(
    problem,
    ga_config,
):
    result_a = run_ga(problem, config=ga_config, seed=999)
    result_b = run_ga(problem, config=ga_config, seed=999)

    assert result_a.best_fitness == pytest.approx(
        result_b.best_fitness
    )
    assert result_a.fitness_history == result_b.fitness_history