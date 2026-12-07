"""Execute repeated algorithm trials with explicitly recorded random seeds."""

from __future__ import annotations

import copy
from collections.abc import Mapping
from dataclasses import asdict, is_dataclass
from typing import Any

from algorithms.GA.genetic_algorithm import run_ga
from algorithms.MA.memetic_algorithm import run_ma
from core.models import Problem
from core.problem import validate_problem_data
from core.result import OptimizationResult


class ExperimentError(RuntimeError):
    """Raised when one or more trials fail.

    The successful trials are kept in ``partial_results`` and every failure is
    described in ``failures`` so the caller can inspect and report it.
    """

    def __init__(
        self,
        algorithm: str,
        failures: list[dict[str, Any]],
        partial_results: list[OptimizationResult] | None = None,
    ) -> None:
        self.algorithm = algorithm
        self.failures = failures
        self.partial_results = partial_results or []

        details = "; ".join(
            f"seed={failure['seed']}: {failure['error_type']}: {failure['error']}"
            for failure in failures
        )
        super().__init__(
            f"{len(failures)} {algorithm} trial(s) failed ({details})"
        )


def _config_snapshot(config: Any) -> dict[str, Any]:
    """Return a plain-dict snapshot that can be stored in a report."""
    if config is None:
        return {}
    if isinstance(config, Mapping):
        return copy.deepcopy(dict(config))
    if is_dataclass(config):
        return asdict(config)
    if hasattr(config, "__dict__"):
        return copy.deepcopy(vars(config))
    return {"value": repr(config)}


def _normalise_algorithm(algorithm: str) -> str:
    name = str(algorithm).strip().upper()
    if name not in {"GA", "MA"}:
        raise ValueError(
            f"Unsupported algorithm: {algorithm!r}. Expected 'GA' or 'MA'."
        )
    return name


def _validate_seeds(seeds: list[int]) -> list[int]:
    if not isinstance(seeds, (list, tuple)):
        raise TypeError("seeds must be a list of integers")

    validated: list[int] = []
    for seed in seeds:
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise TypeError(f"Every seed must be an integer, got {seed!r}.")
        validated.append(seed)

    if len(set(validated)) != len(validated):
        raise ValueError(
            "Every trial must use a different random seed; duplicate seeds: "
            f"{sorted({s for s in validated if validated.count(s) > 1})}"
        )

    return validated


def run_experiment(
    problem: Problem,
    algorithm: str,
    config,
    seeds: list[int],
) -> list[OptimizationResult]:
    """Execute one algorithm once per seed and collect every result.

    The same problem object, evaluator and configuration are used for every
    trial.  Only the random seed changes.  Results record the seed, trial
    index and a snapshot of the configuration in their metadata.

    Raises
    ------
    ExperimentError
        If one or more trials fail.  All failures are reported together and
        any successful results are available through the exception.
    """
    problem_check = validate_problem_data(problem)
    if not problem_check.is_valid:
        messages = "; ".join(v.message for v in problem_check.hard_violations)
        raise ValueError(f"Invalid problem: {messages}")

    algo = _normalise_algorithm(algorithm)
    seed_list = _validate_seeds(seeds)
    if not seed_list:
        return []

    runners = {"GA": run_ga, "MA": run_ma}
    runner = runners[algo]
    config_snapshot = _config_snapshot(config)

    results: list[OptimizationResult] = []
    failures: list[dict[str, Any]] = []

    for trial_index, seed in enumerate(seed_list):
        # Each trial gets its own copy so an algorithm cannot mutate the
        # caller's configuration (or another trial's configuration).
        trial_config = copy.deepcopy(config)

        try:
            result = runner(problem, config=trial_config, seed=seed)
            if not isinstance(result, OptimizationResult):
                raise TypeError(
                    "Algorithm returned "
                    f"{type(result).__name__}, expected OptimizationResult."
                )

            metadata = result.metadata if result.metadata is not None else {}
            metadata["seed"] = seed
            metadata["trial_index"] = trial_index
            metadata["config"] = copy.deepcopy(config_snapshot)
            if algo == "GA":
                metadata["fitness_evaluations"] = _count_ga_evaluations(
                    config_snapshot
                )
            result.metadata = metadata
            results.append(result)

        except Exception as exc:  # noqa: BLE001 - report every failed trial
            failures.append(
                {
                    "seed": seed,
                    "trial_index": trial_index,
                    "error_type": type(exc).__name__,
                    "error": str(exc),
                }
            )

    if failures:
        raise ExperimentError(algo, failures, partial_results=results)

    return results

def _count_ga_evaluations(config: Any) -> int:
    population_size = config.get("population_size", 50)
    generations = config.get("generations", 100)
    elitism_count = config.get("elitism_count", 2)

    selection_calls = (
        (population_size - elitism_count + 1) // 2
    )

    return (
        generations * population_size
        + generations * selection_calls * population_size
        + population_size
    )