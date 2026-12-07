"""Experimental evaluation package for the timetable optimization project."""

from evaluation.benchmark import COMPARISON_METHODOLOGY, ComparisonResult, run_comparison
from evaluation.experiment_runner import ExperimentError, run_experiment
from evaluation.metrics import summarize_results
from evaluation.reports import environment_snapshot, export_summary

__all__ = [
    "COMPARISON_METHODOLOGY",
    "ComparisonResult",
    "ExperimentError",
    "environment_snapshot",
    "export_summary",
    "run_comparison",
    "run_experiment",
    "summarize_results",
]
