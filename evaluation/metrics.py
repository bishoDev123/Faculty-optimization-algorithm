"""Aggregate performance metrics for repeated optimization runs.

The functions in this module are intentionally pure and side-effect free so
that the same definitions are used by tests, reports and the UI.

Conventions
-----------
* Fitness is a score where higher is better (0.0 is ideal).
* ``hard_violations`` is the list of hard-constraint conflicts returned by the
  shared validator/constraint checker.
* A run is *valid* when ``OptimizationResult.validation.is_valid`` is true.
* Execution time is measured by the algorithm in seconds.
* Fitness evaluations are counted by the algorithm (``fitness_evaluations``
  in metadata).  Memetic local-search evaluations are counted separately
  (``local_search_evaluations``).  ``total_evaluations`` is the sum of both.
"""

from __future__ import annotations

import statistics
from typing import Any

from core.result import OptimizationResult


_EMPTY_METRICS: dict[str, Any] = {
    "algorithm": None,
    "num_runs": 0,
    "best_fitness": None,
    "average_fitness": None,
    "mean_fitness": None,
    "worst_fitness": None,
    "median_fitness": None,
    "std_fitness": None,
    "mean_execution_time": 0.0,
    "average_execution_time": 0.0,
    "best_execution_time": None,
    "worst_execution_time": None,
    "total_execution_time": 0.0,
    "mean_hard_violations": 0.0,
    "average_hard_violations": 0.0,
    "max_hard_violations": 0,
    "total_hard_violations": 0,
    "mean_missing_sessions": 0.0,
    "mean_duplicate_sessions": 0.0,
    "valid_runs": 0,
    "invalid_runs": 0,
    "feasibility_rate": 0.0,
    "valid_solution_percentage": 0.0,
    "mean_generations": 0.0,
    "total_fitness_evaluations": 0,
    "mean_fitness_evaluations": 0.0,
    "total_local_search_evaluations": 0,
    "mean_local_search_evaluations": 0.0,
    "total_evaluations": 0,
    "mean_evaluations": 0.0,
}


def _metadata_int(result: OptimizationResult, key: str) -> int:
    """Read a non-negative integer counter from result metadata."""
    value = result.metadata.get(key, 0) if result.metadata else 0
    try:
        return max(0, int(value))
    except (TypeError, ValueError):
        return 0


def _fitness_evaluations(result: OptimizationResult) -> int:
    return _metadata_int(result, "fitness_evaluations")


def _local_search_evaluations(result: OptimizationResult) -> int:
    return _metadata_int(result, "local_search_evaluations")


def _total_evaluations(result: OptimizationResult) -> int:
    if result.metadata and "total_evaluations" in result.metadata:
        return _metadata_int(result, "total_evaluations")
    return _fitness_evaluations(result) + _local_search_evaluations(result)


def _hard_violation_count(result: OptimizationResult) -> int:
    """Number of hard conflicts recorded for the final timetable."""
    return len(result.hard_violations)


def summarize_results(results: list[OptimizationResult]) -> dict:
    """Compute summary performance metrics for a collection of runs.

    Parameters
    ----------
    results:
        Every successful trial returned by the experiment runner.

    Returns
    -------
    dict
        A JSON-serialisable mapping with the required best/average/worst
        fitness, execution-time statistics, hard-violation statistics,
        validity counts/rates and evaluation-budget totals.
    """
    if not results:
        return dict(_EMPTY_METRICS)

    fitnesses = [float(r.best_fitness) for r in results]
    times = [float(r.execution_time) for r in results]
    violation_counts = [_hard_violation_count(r) for r in results]
    missing_counts = [len(r.validation.missing_session_ids) for r in results]
    duplicate_counts = [len(r.validation.duplicate_session_ids) for r in results]
    generations = [int(r.generations) for r in results]
    fitness_evaluations = [_fitness_evaluations(r) for r in results]
    local_search_evaluations = [_local_search_evaluations(r) for r in results]
    total_evaluations = [_total_evaluations(r) for r in results]

    valid_runs = sum(1 for r in results if r.validation.is_valid)
    num_runs = len(results)
    algorithms = {r.algorithm for r in results}
    algorithm = next(iter(algorithms)) if len(algorithms) == 1 else "MIXED"

    mean_fitness = statistics.fmean(fitnesses)
    mean_execution_time = statistics.fmean(times)
    mean_hard_violations = statistics.fmean(violation_counts)
    mean_fitness_evaluations = statistics.fmean(fitness_evaluations)
    mean_local_search_evaluations = statistics.fmean(local_search_evaluations)
    mean_total_evaluations = statistics.fmean(total_evaluations)

    return {
        "algorithm": algorithm,
        "num_runs": num_runs,
        "best_fitness": max(fitnesses),
        "average_fitness": mean_fitness,
        # ``mean_fitness`` is retained as the historical/public name.
        "mean_fitness": mean_fitness,
        "worst_fitness": min(fitnesses),
        "median_fitness": statistics.median(fitnesses),
        # Population standard deviation across the recorded trials.
        "std_fitness": statistics.pstdev(fitnesses) if num_runs > 1 else 0.0,
        "mean_execution_time": mean_execution_time,
        "average_execution_time": mean_execution_time,
        "best_execution_time": min(times),
        "worst_execution_time": max(times),
        "total_execution_time": sum(times),
        "mean_hard_violations": mean_hard_violations,
        "average_hard_violations": mean_hard_violations,
        "max_hard_violations": max(violation_counts),
        "total_hard_violations": sum(violation_counts),
        "mean_missing_sessions": statistics.fmean(missing_counts),
        "mean_duplicate_sessions": statistics.fmean(duplicate_counts),
        "valid_runs": valid_runs,
        "invalid_runs": num_runs - valid_runs,
        "feasibility_rate": valid_runs / num_runs,
        "valid_solution_percentage": (valid_runs / num_runs) * 100.0,
        "mean_generations": statistics.fmean(generations),
        "total_fitness_evaluations": sum(fitness_evaluations),
        "mean_fitness_evaluations": mean_fitness_evaluations,
        "total_local_search_evaluations": sum(local_search_evaluations),
        "mean_local_search_evaluations": mean_local_search_evaluations,
        "total_evaluations": sum(total_evaluations),
        "mean_evaluations": mean_total_evaluations,
    }
