
import pandas as pd
import matplotlib.pyplot as plt


def fitness_history_dataframe(history: list[float]) -> pd.DataFrame:
    """
    Convert fitness history into a DataFrame.
    """

    dataframe = pd.DataFrame({
        "Generation": range(1, len(history) + 1),
        "Fitness": history
    })

    return dataframe


def plot_fitness_history(history: list[float]):
    """
    Plot fitness progression across generations.
    """

    fig, ax = plt.subplots(figsize=(10, 5))

    if not history:
        ax.text(
            0.5,
            0.5,
            "No fitness history available",
            ha="center",
            va="center",
            transform=ax.transAxes
        )

        ax.set_title("Fitness Progression")
        ax.set_axis_off()

        return fig

    dataframe = fitness_history_dataframe(history)

    ax.plot(
        dataframe["Generation"],
        dataframe["Fitness"],
        marker="o",
        linewidth=2,
        markersize=4
    )

    ax.set_title("Fitness Progression Across Generations")
    ax.set_xlabel("Generation")
    ax.set_ylabel("Best Fitness")

    ax.grid(True, linestyle="--", alpha=0.5)

    fig.tight_layout()

    return fig
