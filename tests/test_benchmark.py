# Tests algorithm comparison and recorded results.
import ast
import csv
import inspect
import json
import textwrap
import pytest

from tests.utility import sample_problem
from evaluation.benchmark import run_comparison
from evaluation.experiment_runner import run_experiment
from evaluation.metrics import summarize_results
from evaluation.reports import export_summary


def _is_stub(func) -> bool:
    """Return True if func body only contains an optional docstring and `pass`."""
    try:
        source = textwrap.dedent(inspect.getsource(func))
    except (OSError, TypeError):
        return False
    tree = ast.parse(source)
    fn_def = tree.body[0]
    body = fn_def.body
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        body = body[1:]
    return len(body) == 1 and isinstance(body[0], ast.Pass)


def _require_implemented(*funcs) -> None:
    unimplemented = [fn.__name__ for fn in funcs if _is_stub(fn)]
    if unimplemented:
        pytest.skip(f"Evaluation stub not implemented yet: {', '.join(unimplemented)}")


@pytest.fixture
def ga_config():
    return {
        "population_size": 8,
        "generations": 4,
        "crossover_rate": 0.8,
        "mutation_rate": 0.1,
        "elitism_count": 2,
    }


@pytest.fixture
def ma_config():
    return {
        "population_size": 8,
        "generations": 4,
        "crossover_rate": 0.8,
        "mutation_rate": 0.1,
        "elitism_count": 2,
        "local_search_rate": 0.5,
        "local_search_steps": 2,
    }


# 0. Verify evaluation module public API signatures are always present.
def test_evaluation_api_signatures():
    assert list(inspect.signature(run_experiment).parameters) == [
        "problem",
        "algorithm",
        "config",
        "seeds",
    ]
    assert list(inspect.signature(run_comparison).parameters) == [
        "problem",
        "ga_config",
        "ma_config",
        "seeds",
    ]
    assert list(inspect.signature(summarize_results).parameters) == ["results"]
    assert list(inspect.signature(export_summary).parameters) == ["results", "output_path"]


# 1. run_experiment executes GA and MA across all provided seeds.
@pytest.mark.parametrize("algorithm,expected_name", [("GA", "GA"), ("ga", "GA"), ("MA", "MA"), ("ma", "MA")])
def test_run_experiment_runs_all_seeds(sample_problem, ga_config, ma_config, algorithm, expected_name):
    _require_implemented(run_experiment)
    seeds = [1, 2, 3]
    cfg = ga_config if expected_name == "GA" else ma_config
    results = run_experiment(sample_problem, algorithm, cfg, seeds)

    assert len(results) == len(seeds)
    for res, seed in zip(results, seeds):
        assert res.algorithm == expected_name
        assert res.metadata["seed"] == seed
        assert res.best_timetable is not None


# 2. run_experiment rejects unsupported algorithms, invalid problems, and handles empty seeds.
def test_run_experiment_validation_and_empty_seeds(sample_problem, ga_config):
    _require_implemented(run_experiment)
    assert run_experiment(sample_problem, "GA", ga_config, []) == []

    with pytest.raises(ValueError, match="Unsupported algorithm"):
        run_experiment(sample_problem, "SA", ga_config, [1])

    sample_problem.days = []
    with pytest.raises(ValueError, match="Invalid problem"):
        run_experiment(sample_problem, "GA", ga_config, [1])


# 3. run_comparison evaluates GA and MA under the same seeds.
def test_run_comparison_returns_both_algorithms(sample_problem, ga_config, ma_config):
    _require_implemented(run_comparison, run_experiment)
    seeds = [10, 20]
    comparison = run_comparison(sample_problem, ga_config, ma_config, seeds)

    assert set(comparison.keys()) == {"GA", "MA"}
    assert len(comparison["GA"]) == len(seeds)
    assert len(comparison["MA"]) == len(seeds)
    assert all(r.algorithm == "GA" for r in comparison["GA"])
    assert all(r.algorithm == "MA" for r in comparison["MA"])


# 4. run_comparison is reproducible with identical seeds.
def test_run_comparison_is_reproducible(sample_problem, ga_config, ma_config):
    _require_implemented(run_comparison, run_experiment)
    seeds = [5, 15]
    first = run_comparison(sample_problem, ga_config, ma_config, seeds)
    second = run_comparison(sample_problem, ga_config, ma_config, seeds)

    assert [r.best_fitness for r in first["GA"]] == pytest.approx(
        [r.best_fitness for r in second["GA"]]
    )
    assert [r.best_fitness for r in first["MA"]] == pytest.approx(
        [r.best_fitness for r in second["MA"]]
    )


# 5. summarize_results calculates expected aggregate metrics.
def test_summarize_results_computes_metrics(sample_problem, ga_config):
    _require_implemented(summarize_results, run_experiment)
    results = run_experiment(sample_problem, "GA", ga_config, [1, 2, 3])
    summary = summarize_results(results)

    assert summary["algorithm"] == "GA"
    assert summary["num_runs"] == 3
    assert summary["best_fitness"] == pytest.approx(max(r.best_fitness for r in results))
    assert summary["worst_fitness"] == pytest.approx(min(r.best_fitness for r in results))
    assert summary["mean_fitness"] == pytest.approx(
        sum(r.best_fitness for r in results) / len(results)
    )
    assert summary["std_fitness"] >= 0.0
    assert summary["total_execution_time"] == pytest.approx(
        sum(r.execution_time for r in results)
    )
    assert 0.0 <= summary["feasibility_rate"] <= 1.0
    assert summary["valid_runs"] == sum(1 for r in results if r.validation.is_valid)


# 6. summarize_results handles empty and single-run inputs.
def test_summarize_results_edge_cases(sample_problem, ga_config):
    _require_implemented(summarize_results, run_experiment)
    empty = summarize_results([])
    assert empty["num_runs"] == 0
    assert empty["best_fitness"] is None
    assert empty["feasibility_rate"] == 0.0

    single_run = run_experiment(sample_problem, "GA", ga_config, [42])
    single = summarize_results(single_run)
    assert single["num_runs"] == 1
    assert single["std_fitness"] == 0.0
    assert single["best_fitness"] == single["worst_fitness"] == single["mean_fitness"]


# 7. export_summary writes valid JSON and CSV reports.
def test_export_summary_json_and_csv(tmp_path, sample_problem, ga_config, ma_config):
    _require_implemented(export_summary, summarize_results, run_comparison, run_experiment)
    comparison = run_comparison(sample_problem, ga_config, ma_config, [1, 2])

    json_path = tmp_path / "reports" / "summary.json"
    export_summary(comparison, str(json_path))
    assert json_path.is_file()

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert set(payload.keys()) == {"summary", "runs"}
    assert set(payload["summary"].keys()) == {"GA", "MA"}
    assert len(payload["runs"]["GA"]) == 2
    assert len(payload["runs"]["MA"]) == 2

    csv_path = tmp_path / "reports" / "summary.csv"
    export_summary(comparison, str(csv_path))
    assert csv_path.is_file()

    with csv_path.open("r", encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    assert [row["algorithm"] for row in rows] == ["GA", "MA"]
    assert [int(row["num_runs"]) for row in rows] == [2, 2]


# 8. export_summary rejects invalid payloads.
def test_export_summary_invalid_payload_raises(tmp_path):
    _require_implemented(export_summary)
    with pytest.raises(ValueError, match="Unsupported results format"):
        export_summary({"GA": "invalid"}, str(tmp_path / "bad.json"))


# 9. End-to-end comparison on the bundled input_example.json dataset.
def test_end_to_end_comparison_on_example_dataset():
    _require_implemented(run_comparison, run_experiment, summarize_results)
    from pathlib import Path
    from data.datasets import load_problem

    dataset_path = Path(__file__).parent.parent / "data" / "raw" / "input_example.json"
    problem = load_problem(str(dataset_path))
    ga_cfg = {"population_size": 6, "generations": 3, "crossover_rate": 0.8, "mutation_rate": 0.1, "elitism_count": 1}
    ma_cfg = {**ga_cfg, "local_search_rate": 0.5, "local_search_steps": 2}

    comparison = run_comparison(problem, ga_cfg, ma_cfg, seeds=[1, 2])
    ga_summary = summarize_results(comparison["GA"])
    ma_summary = summarize_results(comparison["MA"])

    assert ga_summary["num_runs"] == 2
    assert ma_summary["num_runs"] == 2
    assert ga_summary["best_fitness"] <= 0.0
    assert ma_summary["best_fitness"] <= 0.0
