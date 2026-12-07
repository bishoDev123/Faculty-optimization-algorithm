"""Export benchmark summaries and per-run records.

JSON reports contain:
* aggregate metrics per algorithm,
* one record per trial (algorithm, seed, config, metrics, validation,
  fitness history, evaluation counters, environment and final timetable).

CSV reports contain the aggregate metrics table (one row per algorithm).
"""

from __future__ import annotations

import csv
import json
import os
import platform
import sys
from collections.abc import Mapping
from dataclasses import asdict, is_dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from core.result import OptimizationResult
from evaluation.metrics import summarize_results


CSV_FIELDS = [
    "algorithm",
    "num_runs",
    "best_fitness",
    "average_fitness",
    "mean_fitness",
    "worst_fitness",
    "median_fitness",
    "std_fitness",
    "mean_execution_time",
    "average_execution_time",
    "best_execution_time",
    "worst_execution_time",
    "total_execution_time",
    "mean_hard_violations",
    "average_hard_violations",
    "max_hard_violations",
    "total_hard_violations",
    "mean_missing_sessions",
    "mean_duplicate_sessions",
    "valid_runs",
    "invalid_runs",
    "feasibility_rate",
    "valid_solution_percentage",
    "mean_generations",
    "total_fitness_evaluations",
    "mean_fitness_evaluations",
    "total_local_search_evaluations",
    "mean_local_search_evaluations",
    "total_evaluations",
    "mean_evaluations",
]


def environment_snapshot() -> dict[str, Any]:
    """Return reproducible hardware/software environment information."""
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "system": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count(),
    }


def _serialize_violation(violation: Any) -> dict[str, Any]:
    if is_dataclass(violation) and not isinstance(violation, type):
        return asdict(violation)
    if isinstance(violation, Mapping):
        return dict(violation)
    return {"message": str(violation)}


def _serialize_timetable(result: OptimizationResult) -> dict[str, Any]:
    assignments = result.best_timetable.assignments if result.best_timetable else []
    return {
        "assignments": [
            {
                "session_id": assignment.session_id,
                "room_id": assignment.room_id,
                "day": assignment.day,
                "start_slot": assignment.start_slot,
            }
            for assignment in assignments
        ]
    }


def _experiment_metadata(results: Any) -> dict[str, Any] | None:
    """Read optional comparison-level metadata attached by run_comparison."""
    methodology = getattr(results, "methodology", None)
    seeds = getattr(results, "seeds", None)
    if methodology is None and seeds is None:
        return None

    return {
        "methodology": methodology,
        "seeds": seeds,
        "configs": {
            "GA": getattr(results, "ga_config", None),
            "MA": getattr(results, "ma_config", None),
        },
        "problem": getattr(results, "problem_summary", None),
        "budget": getattr(results, "budget", None),
        "budget_difference": getattr(results, "budget_difference", None),
        "budget_ratio": getattr(results, "budget_ratio", None),
    }


def _serialize_run(
    result: OptimizationResult,
    environment: dict[str, Any],
    experiment: dict[str, Any] | None,
) -> dict[str, Any]:
    metadata = dict(result.metadata or {})
    validation = result.validation
    local_search = int(metadata.get("local_search_evaluations", 0) or 0)
    fitness_evaluations = int(metadata.get("fitness_evaluations", 0) or 0)
    total_evaluations = int(
        metadata.get("total_evaluations", fitness_evaluations + local_search)
        or 0
    )

    return {
        "algorithm": result.algorithm,
        "seed": metadata.get("seed"),
        "trial_index": metadata.get("trial_index"),
        "best_fitness": result.best_fitness,
        "execution_time": result.execution_time,
        "generations": result.generations,
        "hard_violation_count": len(result.hard_violations),
        "hard_violations": [
            _serialize_violation(violation)
            for violation in result.hard_violations
        ],
        "missing_session_ids": list(validation.missing_session_ids),
        "duplicate_session_ids": list(validation.duplicate_session_ids),
        "is_valid": validation.is_valid,
        "fitness_history": list(result.fitness_history),
        "fitness_evaluations": fitness_evaluations,
        "local_search_evaluations": local_search,
        "total_evaluations": total_evaluations,
        "config": metadata.get("config"),
        "metadata": metadata,
        "environment": environment,
        "experiment": experiment,
        "best_timetable": _serialize_timetable(result),
    }


def export_summary(results: dict, output_path: str) -> None:
    """Export benchmark results to JSON or CSV.

    ``.csv`` paths write the aggregate table.  Every other path writes a JSON
    report with the aggregate summary and per-trial records.  Parent
    directories are created automatically.
    """
    if not isinstance(results, Mapping):
        raise ValueError(
            "Unsupported results format: expected a mapping of "
            "algorithm -> list[OptimizationResult] or algorithm -> summary dict."
        )

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    summary: dict[str, dict] = {}
    runs: dict[str, list[dict]] = {}

    for algo_name, entries in results.items():
        if isinstance(entries, list) and all(
            isinstance(result, OptimizationResult) for result in entries
        ):
            summary[algo_name] = summarize_results(entries)
            runs[algo_name] = entries
        elif isinstance(entries, Mapping):
            summary[algo_name] = dict(entries)
            runs[algo_name] = []
        else:
            raise ValueError(
                f"Unsupported results format for {algo_name!r}: "
                "expected list[OptimizationResult] or dict."
            )

    if path.suffix.lower() == ".csv":
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
            writer.writeheader()
            for algo_name, row in summary.items():
                csv_row = {key: row.get(key) for key in CSV_FIELDS}
                csv_row["algorithm"] = algo_name
                writer.writerow(csv_row)
        return

    environment = environment_snapshot()
    experiment = _experiment_metadata(results)
    serialized_runs = {
        algo_name: [
            _serialize_run(result, environment, experiment)
            for result in algo_results
        ]
        for algo_name, algo_results in runs.items()
    }

    payload = {
        "summary": summary,
        "runs": serialized_runs,
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
