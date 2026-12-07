"""Run GA and MA under the same dataset, evaluator, seeds and metrics.

Fair-comparison methodology
---------------------------
Both algorithms receive the same ``Problem`` object, the same random seeds,
and the same generation-level hyperparameters by default.  Both use the
shared ``core.fitness.calculate_fitness`` evaluator and the shared hard
constraint checker.

The Memetic Algorithm performs additional local-search fitness evaluations.
These are counted separately in ``OptimizationResult.metadata`` and added to
the total evaluation budget.  The comparison therefore reports:

* fitness results under the recorded budget,
* total fitness evaluations,
* local-search evaluations (MA),
* total evaluations and the MA/GA budget ratio.

No single run is used to claim an algorithm is better; consumers should
compare the repeated-trial summaries from :func:`evaluation.metrics.summarize_results`.
"""

from __future__ import annotations

import copy
from typing import Any

from core.fitness import calculate_fitness
from core.models import Problem
from core.result import OptimizationResult
from evaluation.experiment_runner import _config_snapshot, run_experiment
from evaluation.metrics import summarize_results


COMPARISON_METHODOLOGY = (
    "GA and MA are executed on the same Problem, with the same random seeds "
    "and the same hard-constraint checker. Both use the shared "
    "core.fitness.calculate_fitness evaluator. A matched-generation comparison "
    "keeps population size, generations, crossover/mutation rates and elitism "
    "equal; the actual configuration of every trial is recorded in the report. "
    "MA's additional local-search fitness evaluations are recorded separately "
    "and included in its total evaluation budget. Fitness is higher-is-better "
    "(0.0 ideal); a valid solution is one accepted by "
    "core.validator.validate_timetable. Conclusions must be based on repeated "
    "trials, not a single run."
)


class ComparisonResult(dict):
    """Dictionary-compatible benchmark result with experiment metadata.

    The ``"GA"`` and ``"MA"`` keys hold ``list[OptimizationResult]`` so the
    result can be passed directly to ``summarize_results``, reports and the
    visualization layer.  The extra attributes expose the seeds, configs,
    problem characteristics and evaluation budgets for reproducibility.
    """

    def __init__(
        self,
        ga_results: list[OptimizationResult],
        ma_results: list[OptimizationResult],
        *,
        seeds: list[int],
        ga_config: dict[str, Any],
        ma_config: dict[str, Any],
        problem_summary: dict[str, int],
        budget: dict[str, dict[str, Any]],
    ) -> None:
        super().__init__({"GA": ga_results, "MA": ma_results})
        self.seeds = list(seeds)
        self.ga_config = copy.deepcopy(ga_config)
        self.ma_config = copy.deepcopy(ma_config)
        self.problem_summary = dict(problem_summary)
        self.budget = budget
        self.methodology = COMPARISON_METHODOLOGY

        ga_total = budget["GA"]["total_evaluations"]
        ma_total = budget["MA"]["total_evaluations"]
        self.budget_difference = ma_total - ga_total
        self.budget_ratio = (ma_total / ga_total) if ga_total else None


def _problem_summary(problem: Problem) -> dict[str, int]:
    return {
        "num_lecturers": len(problem.lecturers),
        "num_groups": len(problem.groups),
        "num_rooms": len(problem.rooms),
        "num_courses": len(problem.courses),
        "num_sessions": len(problem.sessions),
        "num_days": len(problem.days),
        "slots_per_day": int(problem.slots_per_day),
    }


def _verify_shared_evaluator(
    results: list[OptimizationResult],
    problem: Problem,
) -> None:
    """Fail loudly if a reported fitness does not match the shared evaluator."""
    for result in results:
        expected = calculate_fitness(result.best_timetable, problem)
        if result.best_fitness != expected:
            raise RuntimeError(
                f"{result.algorithm} reported fitness {result.best_fitness!r} "
                f"but the shared evaluator returned {expected!r}."
            )


def _budget_summary(results: list[OptimizationResult]) -> dict[str, Any]:
    summary = summarize_results(results)
    total = int(summary["total_evaluations"])
    local = int(summary["total_local_search_evaluations"])
    return {
        "num_runs": int(summary["num_runs"]),
        "total_fitness_evaluations": int(summary["total_fitness_evaluations"]),
        "mean_fitness_evaluations": summary["mean_fitness_evaluations"],
        "total_local_search_evaluations": local,
        "mean_local_search_evaluations": summary["mean_local_search_evaluations"],
        "total_evaluations": total,
        "mean_evaluations": summary["mean_evaluations"],
        "local_search_share": (local / total) if total else 0.0,
    }


def run_comparison(
    problem: Problem,
    ga_config,
    ma_config,
    seeds: list[int],
) -> dict[str, list[OptimizationResult]]:
    """Run GA and MA on the same problem and the same recorded seeds.

    Returns a :class:`ComparisonResult` (a ``dict`` with ``"GA"`` and
    ``"MA"`` keys) containing:
        - every GA result,
        - every MA result,
        - evaluation-budget totals for both algorithms,
        - the seeds, configuration snapshots, problem characteristics and
          comparison methodology.

    Raises
    ------
    ValueError
        For an invalid problem, unsupported algorithm or invalid seeds.
    evaluation.experiment_runner.ExperimentError
        If a trial fails.
    RuntimeError
        If a result's fitness does not match the shared evaluator.
    """
    seed_list = list(seeds)
    ga_snapshot = _config_snapshot(ga_config)
    ma_snapshot = _config_snapshot(ma_config)

    ga_results = run_experiment(problem, "GA", ga_config, seed_list)
    ma_results = run_experiment(problem, "MA", ma_config, seed_list)

    if len(ga_results) != len(ma_results):
        raise RuntimeError(
            "GA and MA produced a different number of trial results: "
            f"{len(ga_results)} vs {len(ma_results)}."
        )

    _verify_shared_evaluator(ga_results, problem)
    _verify_shared_evaluator(ma_results, problem)

    budgets = {
        "GA": _budget_summary(ga_results),
        "MA": _budget_summary(ma_results),
    }

    return ComparisonResult(
        ga_results,
        ma_results,
        seeds=seed_list,
        ga_config=ga_snapshot,
        ma_config=ma_snapshot,
        problem_summary=_problem_summary(problem),
        budget=budgets,
    )
