"""Cross-module integration tests for the complete timetable pipeline."""

import ast
import inspect
import json
import textwrap
from pathlib import Path

import pytest

from core.constraints import find_conflicts
from core.fitness import calculate_fitness
from core.models import Problem
from core.problem import validate_problem_data
from core.result import OptimizationResult
from core.validator import validate_timetable
from data.datasets import load_problem
from evaluation.benchmark import run_comparison
from evaluation.experiment_runner import run_experiment
from evaluation.metrics import summarize_results
from evaluation.reports import export_summary
from tests.utility import sample_problem


DATASET = Path(__file__).parent.parent / "data" / "raw" / "input_example.json"
GA_CONFIG = {
    "population_size": 6,
    "generations": 2,
    "crossover_rate": 0.8,
    "mutation_rate": 0.1,
    "elitism_count": 1,
}
MA_CONFIG = {
    **GA_CONFIG,
    "local_search_rate": 0.5,
    "local_search_steps": 1,
}


def _is_stub(func) -> bool:
    """Return True if a function body is only a docstring and ``pass``."""
    try:
        source = textwrap.dedent(inspect.getsource(func))
    except (OSError, TypeError):
        return False
    tree = ast.parse(source)
    body = tree.body[0].body
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        body = body[1:]
    return len(body) == 1 and isinstance(body[0], ast.Pass)


@pytest.fixture(scope="module")
def example_problem() -> Problem:
    return load_problem(str(DATASET))


def test_dataset_loads_and_is_valid(example_problem):
    assert isinstance(example_problem, Problem)
    assert validate_problem_data(example_problem).is_valid

    assert len(example_problem.lecturers) == 4
    assert len(example_problem.groups) == 3
    assert len(example_problem.rooms) == 4
    assert len(example_problem.courses) == 6
    assert len(example_problem.sessions) == 14
    assert len(example_problem.days) == 5
    assert example_problem.slots_per_day == 6


def test_input_validation_rejects_broken_dataset(tmp_path):
    data = {
        "days": ["Sunday"],
        "slots_per_day": 6,
        "lecturers": [{"id": "L1", "name": "A"}],
        "groups": [{"id": "G1", "name": "G", "size": 20}],
        "rooms": [{"id": "R1", "name": "R", "capacity": 30}],
        "courses": [
            {
                "id": "C1",
                "name": "C",
                "lecturer_id": "MISSING",
                "group_id": "G1",
                "weekly_hours": 2,
                "duration": 1,
            }
        ],
    }
    path = tmp_path / "broken.json"
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(ValueError, match="INVALID_LECTURER_REFERENCE"):
        load_problem(str(path))


def test_sessions_are_generated_from_courses(example_problem):
    session_ids = [session.id for session in example_problem.sessions]
    assert len(session_ids) == len(set(session_ids)) == 14
    assert "C1-S1" in session_ids
    assert "C2-S2" in session_ids
    assert "C6-S3" in session_ids

    courses = {course.id: course for course in example_problem.courses}
    for session in example_problem.sessions:
        course = courses[session.course_id]
        assert session.lecturer_id == course.lecturer_id
        assert session.group_id == course.group_id
        assert session.duration == course.duration


def test_ga_and_ma_optimize_the_same_problem(example_problem):
    comparison = run_comparison(
        example_problem, GA_CONFIG, MA_CONFIG, seeds=[1, 2]
    )

    assert set(comparison.keys()) == {"GA", "MA"}
    assert len(comparison["GA"]) == len(comparison["MA"]) == 2

    for algorithm in ("GA", "MA"):
        for result in comparison[algorithm]:
            assert isinstance(result, OptimizationResult)
            assert result.algorithm == algorithm
            assert result.best_timetable is not None

            # Both algorithms must report fitness from the shared evaluator.
            assert result.best_fitness == pytest.approx(
                calculate_fitness(result.best_timetable, example_problem)
            )

            # Final timetables are validated by the shared validator and the
            # reported conflicts come from the shared constraint checker.
            validation = validate_timetable(result.best_timetable, example_problem)
            assert validation.is_valid == result.validation.is_valid
            assert result.hard_violations == find_conflicts(
                result.best_timetable, example_problem
            )


def test_repeated_trials_are_recorded(example_problem):
    results = run_experiment(
        example_problem, "GA", GA_CONFIG, seeds=[3, 4, 5]
    )
    
    for result in results:
        print(result.metadata)
    
    summary = summarize_results(results)

    assert [result.metadata["seed"] for result in results] == [3, 4, 5]
    assert [result.metadata["trial_index"] for result in results] == [0, 1, 2]
    assert summary["num_runs"] == 3
    assert summary["algorithm"] == "GA"
    assert summary["total_fitness_evaluations"] > 0


def test_benchmark_results_can_be_exported(tmp_path, example_problem):
    comparison = run_comparison(
        example_problem, GA_CONFIG, MA_CONFIG, seeds=[1]
    )
    json_path = tmp_path / "reports" / "integration.json"
    csv_path = tmp_path / "reports" / "integration.csv"

    export_summary(comparison, str(json_path))
    export_summary(comparison, str(csv_path))

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert set(payload.keys()) == {"summary", "runs"}
    assert set(payload["summary"].keys()) == {"GA", "MA"}
    assert payload["summary"]["GA"]["num_runs"] == 1
    assert payload["summary"]["MA"]["num_runs"] == 1
    assert csv_path.is_file()
    assert "total_evaluations" in csv_path.read_text(encoding="utf-8")


def test_visualization_can_consume_results(sample_problem):
    """Integration check for the visualization team's public interface.

    The visualization module is owned by another team member.  If it is still
    a stub, the test is skipped and reports the integration gap instead of
    silently modifying that module.
    """
    pd = pytest.importorskip("pandas")

    from visualization.charts import (
        fitness_history_dataframe,
        plot_fitness_history,
    )
    from visualization.comparison_view import build_comparison_rows
    from visualization.timetable_view import timetable_to_dataframe

    stubs = [
        function.__name__
        for function in (
            build_comparison_rows,
            fitness_history_dataframe,
            plot_fitness_history,
            timetable_to_dataframe,
        )
        if _is_stub(function)
    ]
    if stubs:
        pytest.skip(
            "Visualization module is not implemented yet: "
            + ", ".join(stubs)
        )

    from evaluation.experiment_runner import run_experiment

    results = run_experiment(
        sample_problem,
        "GA",
        {"population_size": 4, "generations": 1, "elitism_count": 1},
        [1],
    )
    rows = build_comparison_rows({"GA": results})
    assert isinstance(rows, list) and rows

    frame = fitness_history_dataframe(results[0].fitness_history)
    assert isinstance(frame, pd.DataFrame)

    timetable_frame = timetable_to_dataframe(
        results[0].best_timetable, sample_problem
    )
    assert isinstance(timetable_frame, pd.DataFrame)
