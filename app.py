# ==============================
#          Imports
# ==============================

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

# Data Loading
from data.datasets import load_problem

# Optimization Algorithms
from algorithms.GA.genetic_algorithm import run_ga
from algorithms.MA.memetic_algorithm import run_ma

# Benchmarking
from evaluation.benchmark import run_comparison

# Visualization
from visualization.timetable_view import timetable_to_dataframe
from visualization.charts import (
    fitness_history_dataframe,
    plot_fitness_history
)
from visualization.comparison_view import build_comparison_rows

# save file JSON temporarily
import tempfile



# ==============================
#        Page Setup
# ==============================

st.set_page_config(
    page_title="Faculty Timetable Scheduler",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="expanded"
)

#----------Application Header------

st.title("Faculty Timetable Scheduler")

st.caption(
    "University Timetable Scheduling "
    "using Genetic Algorithm and Memetic Algorithm"
)

st.divider()




#-----------------Input Section---------


st.header("1. Input Dataset")

# Store the loaded problem
if "problem" not in st.session_state:
    st.session_state.problem = None

if "dataset_name" not in st.session_state:
    st.session_state.dataset_name = None


# Dataset selection
dataset_option = st.radio(
    "Choose your dataset source:",
    ["Use Example Dataset", "Upload JSON Dataset"],
    horizontal=True
)


uploaded_file = None

if dataset_option == "Use Example Dataset":

    st.info("The default example dataset will be used.")

else:

    uploaded_file = st.file_uploader(
        "Upload your scheduling dataset",
        type=["json"],
        help="Please upload a JSON file containing the scheduling problem."
    )


# Load Dataset Button
load_button_disabled = (
    dataset_option == "Upload JSON Dataset"
    and uploaded_file is None
)

if st.button(
    "Load Dataset",
    disabled=load_button_disabled
):

    try:

        if dataset_option == "Use Example Dataset":

            dataset_path = (
                Path(__file__).resolve().parent
                / "data"
                / "raw"
                / "input_example.json"
            )

            problem = load_problem(str(dataset_path))

            dataset_name = "Example Dataset"

        else:

            with tempfile.TemporaryDirectory() as temp_dir:

                dataset_path = (
                    Path(temp_dir)
                    / Path(uploaded_file.name).name
                )

                dataset_path.write_bytes(uploaded_file.getvalue())

                problem = load_problem(str(dataset_path))

                dataset_name = uploaded_file.name

        # Save loaded data in session state
        st.session_state.problem = problem
        st.session_state.dataset_name = dataset_name

        st.success(f"{dataset_name} loaded successfully!")

    except Exception as error:

        st.session_state.problem = None
        st.session_state.dataset_name = None

        st.error(f"Failed to load dataset: {error}")


# Display loaded dataset information
if st.session_state.problem is not None:

    st.divider()

    st.success(
        f"Current Dataset: {st.session_state.dataset_name}"
    )

else:

    st.warning("Please select and load a dataset to continue.")





#-------------Problem Overview------------------


st.header("2. Problem Overview")

if st.session_state.problem is not None:

    problem = st.session_state.problem

    # Count problem components
    number_of_courses = len(problem.courses)
    number_of_lecturers = len(problem.lecturers)
    number_of_groups = len(problem.groups)
    number_of_rooms = len(problem.rooms)
    number_of_days = len(problem.days)
    number_of_sessions = len(problem.sessions)

    # First row
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="Courses",
            value=number_of_courses
        )

    with col2:
        st.metric(
            label="Lecturers",
            value=number_of_lecturers
        )

    with col3:
        st.metric(
            label="Student Groups",
            value=number_of_groups
        )

    # Second row
    col4, col5, col6 = st.columns(3)

    with col4:
        st.metric(
            label="Rooms",
            value=number_of_rooms
        )

    with col5:
        st.metric(
            label="Days",
            value=number_of_days
        )

    with col6:
        st.metric(
            label="Sessions",
            value=number_of_sessions
        )

else:

    st.info(
        "Load a dataset first to view the problem overview."
    )

st.divider()





#----------------Optimization Settings---------------------

st.header("3. Optimization Settings")

if st.session_state.problem is not None:

    # Choose optimization algorithm
    algorithm = st.selectbox(
        "Select Optimization Algorithm",
        ["Genetic Algorithm (GA)", "Memetic Algorithm (MA)"]
    )

    st.divider()

    st.subheader("Algorithm Parameters")

    # Common parameters
    col1, col2 = st.columns(2)

    with col1:
        population_size = st.number_input(
            "Population Size",
            min_value=2,
            value=50,
            step=1
        )

        generations = st.number_input(
            "Generations",
            min_value=1,
            value=100,
            step=1
        )

        crossover_rate = st.slider(
            "Crossover Rate",
            min_value=0.0,
            max_value=1.0,
            value=0.8,
            step=0.05
        )

    with col2:
        mutation_rate = st.slider(
            "Mutation Rate",
            min_value=0.0,
            max_value=1.0,
            value=0.1,
            step=0.05
        )

        elitism_count = st.number_input(
            "Elitism Count",
            min_value=0,
            max_value=int(population_size),
            value=2,
            step=1
        )

    # Build configuration
    algorithm_config = {
        "population_size": int(population_size),
        "generations": int(generations),
        "crossover_rate": float(crossover_rate),
        "mutation_rate": float(mutation_rate),
        "elitism_count": int(elitism_count)
    }

    # Additional parameters for MA
    if algorithm == "Memetic Algorithm (MA)":

        st.divider()
        st.subheader("Local Search Parameters")

        col3, col4 = st.columns(2)

        with col3:
            local_search_rate = st.slider(
                "Local Search Rate",
                min_value=0.0,
                max_value=1.0,
                value=0.2,
                step=0.05
            )

        with col4:
            local_search_steps = st.number_input(
                "Local Search Steps",
                min_value=1,
                value=5,
                step=1
            )

        algorithm_config.update({
            "local_search_rate": float(local_search_rate),
            "local_search_steps": int(local_search_steps)
        })

    # Save selected settings
    st.session_state.selected_algorithm = algorithm
    st.session_state.algorithm_config = algorithm_config

else:

    st.info("Load a dataset first to configure the optimization.")

st.divider()






#-----------------Run & Results------------------

st.header("4. Run & Results")

if st.session_state.problem is not None:

    st.write(
        f"Selected Algorithm: "
        f"**{st.session_state.selected_algorithm}**"
    )

    if st.button("Run Optimization", type="primary"):

        try:

            with st.spinner("Running optimization..."):

                problem = st.session_state.problem
                config = st.session_state.algorithm_config

                # Run selected algorithm
                if st.session_state.selected_algorithm == "Genetic Algorithm (GA)":

                    result = run_ga(
                        problem,
                        config=config
                    )

                else:

                    result = run_ma(
                        problem,
                        config=config
                    )

                # Save optimization result
                st.session_state.optimization_result = result

            st.success("Optimization completed successfully!")

        except Exception as error:

            st.error(f"Optimization failed: {error}")

            st.session_state.optimization_result = None


    # Display optimization results
    if st.session_state.get("optimization_result") is not None:

        result = st.session_state.optimization_result

        st.divider()

        st.subheader("Optimization Performance")

        # Performance metrics
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Best Fitness",
                f"{result.best_fitness:.4f}"
            )

        with col2:
            st.metric(
                "Execution Time",
                f"{result.execution_time:.4f} s"
            )

        with col3:
            st.metric(
                "Generations",
                result.generations
            )

        # Validation information
        st.subheader("Validation Results")

        validation = result.validation

        if validation is not None:

            if validation.is_valid:
                st.success("The generated timetable is valid.")

            else:
                st.warning("The generated timetable contains violations.")

            col4, col5 = st.columns(2)

            with col4:
                st.metric(
                    "Hard Violations",
                    len(result.hard_violations)
                )

            with col5:
                st.metric(
                    "Validation Status",
                    "Valid" if validation.is_valid else "Invalid"
                )

        else:

            st.info("Validation information is not available.")


        # Fitness History
        st.divider()

        st.subheader("Fitness History")

        if result.fitness_history:

            fitness_df = fitness_history_dataframe(
                result.fitness_history
            )

            st.line_chart(
                fitness_df.set_index("Generation")
            )

        else:

            st.info("No fitness history is available.")


        # Generated Timetable
        st.divider()

        st.subheader("Generated Timetable")

        if result.best_timetable is not None:

            timetable_df = timetable_to_dataframe(
                result.best_timetable,
                problem
            )

            st.dataframe(
                timetable_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning("No timetable was generated.")

else:

    st.info("Load a dataset first to run the optimization.")

st.divider()







#----------------Comparison---------------

st.header("5. GA vs MA Comparison")

if st.session_state.problem is not None:

    st.write(
        "Compare Genetic Algorithm and Memetic Algorithm "
        "using the same dataset and random seeds."
    )

    col1, col2 = st.columns(2)

    with col1:
        number_of_runs = st.number_input(
            "Number of Runs",
            min_value=1,
            value=5,
            step=1
        )

    with col2:
        starting_seed = st.number_input(
            "Starting Seed",
            min_value=0,
            value=42,
            step=1
        )

    if st.button("Run Comparison", type="primary"):

        try:

            with st.spinner("Running GA and MA comparison..."):

                problem = st.session_state.problem

                # Get the current optimization configuration
                current_config = st.session_state.algorithm_config

                # Common parameters for both algorithms
                common_config = {
                    "population_size": current_config["population_size"],
                    "generations": current_config["generations"],
                    "crossover_rate": current_config["crossover_rate"],
                    "mutation_rate": current_config["mutation_rate"],
                    "elitism_count": current_config["elitism_count"]
                }

                # GA configuration
                ga_config = common_config.copy()

                # MA configuration
                ma_config = common_config.copy()

                ma_config.update({
                    "local_search_rate": current_config.get(
                        "local_search_rate", 0.2
                    ),
                    "local_search_steps": current_config.get(
                        "local_search_steps", 5
                    )
                })

                # Generate reproducible seeds
                seeds = list(
                    range(
                        int(starting_seed),
                        int(starting_seed) + int(number_of_runs)
                    )
                )

                # Run comparison
                comparison_results = run_comparison(
                    problem,
                    ga_config,
                    ma_config,
                    seeds
                )

                # Build comparison table
                comparison_rows = build_comparison_rows(
                    comparison_results
                )

                # Save comparison results
                st.session_state.comparison_results = comparison_results
                st.session_state.comparison_rows = comparison_rows

            st.success("Comparison completed successfully!")

        except Exception as error:

            st.error(f"Comparison failed: {error}")

            st.session_state.comparison_results = None
            st.session_state.comparison_rows = None


    # Display comparison results
    if st.session_state.get("comparison_rows") is not None:

        st.divider()

        st.subheader("Comparison Results")

        comparison_df = pd.DataFrame(
            st.session_state.comparison_rows
        )

        st.dataframe(
            comparison_df,
            use_container_width=True,
            hide_index=True
        )

        # Compare best fitness
        st.subheader("Best Fitness Comparison")

        fitness_chart_df = comparison_df[
            ["Algorithm", "Best Fitness"]
        ].set_index("Algorithm")

        st.bar_chart(fitness_chart_df)

        # Compare execution time
        st.subheader("Execution Time Comparison")

        time_chart_df = comparison_df[
            ["Algorithm", "Execution Time (s)"]
        ].set_index("Algorithm")

        st.bar_chart(time_chart_df)

else:

    st.info("Load a dataset first to compare the algorithms.")

st.divider()






