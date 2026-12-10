
# Displays GA-versus-MA comparisons

from core.result import OptimizationResult
from evaluation.metrics import summarize_results


def build_comparison_rows(
    results_by_algorithm: dict[str, list[OptimizationResult]]
) -> list[dict]:
    """
    Build comparison rows for GA and MA using repeated optimization results.
    """

    comparison_rows = []

    for algorithm, results in results_by_algorithm.items():

        # Calculate summary metrics for the algorithm
        metrics = summarize_results(results)

        # Handle algorithms with no results
        if not results:
            comparison_rows.append({
                "Algorithm": algorithm,
                "Number of Runs": 0,
                "Best Fitness": None,
                "Average Fitness": None,
                "Execution Time (s)": None,
                "Hard Violations": None,
                "Generations": None,
                "Valid Runs": 0,
                "Validity (%)": 0.0,
                "Best Timetable Valid": None
            })

            continue

        # Find the result with the highest fitness
        best_result = max(
            results,
            key=lambda result: result.best_fitness
        )

        # Prepare comparison row
        row = {
            "Algorithm": algorithm,
            "Number of Runs": metrics["num_runs"],
            "Best Fitness": metrics["best_fitness"],
            "Average Fitness": metrics["average_fitness"],
            "Execution Time (s)": metrics["mean_execution_time"],
            "Hard Violations": metrics["mean_hard_violations"],
            "Generations": metrics["mean_generations"],
            "Valid Runs": metrics["valid_runs"],
            "Validity (%)": metrics["valid_solution_percentage"],
            "Best Timetable Valid": best_result.validation.is_valid
        }

        comparison_rows.append(row)

    return comparison_rows
