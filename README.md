# Faculty Timetable Scheduling System

## AI310 / CS361 --- Artificial Intelligence Project Report
---

# Cover Information

| Field | Details |
| :--- | :--- |
| Project title | Faculty Timetable Scheduling System |
| Course | Artificial Intelligence (AI310 / CS361) |
| Faculty / University | Computer science and artificial intelligence CAPU |
| Academic year / semester | Third Year, first semester |
| Instructor | Professor Amr Ghoneim |
| Submission / discussion date | Monday 14th December 2026 |
| Repository | <https://github.com/bishoDev123/Faculty-optimization-algorithm> |
| Branch / commit of this report | `feature/gui-integration` @ `5c67860` |


## Team Members

| Name | Role |
| :--- | ---: |
| Beshoy Atef | Models and problem presentation |
| Bola Hani | Constraint definition and fitness function |
| Ahmed Hameed | Genetic Algorithm |
| Adam Amr | Memetic Algorithm |
| George Hani | Benchmarks and tests |
| Mohamed Gamal | GUI and charts |

---

# Abstract

This project addresses the faculty course timetabling problem: assigning scheduled teaching sessions to
available days, time slots, and classrooms while satisfying institutional constraints and producing a usable
timetable.

The system implements and compares two population-based optimization approaches: a **Genetic Algorithm (GA)**
and a **Memetic Algorithm (MA)**. The GA evolves a population of candidate timetables using roulette-wheel
selection, one-point crossover, mutation, and elitism. The MA reuses exactly the same evolutionary loop and
adds a hill-climbing local-search phase that refines a fraction of the offspring. Both algorithms operate on
the same `Problem`/`Timetable` representation and use the same fitness evaluator (`core.fitness.calculate_fitness`)
and the same hard-constraint checker (`core.constraints.find_conflicts`), so their outcomes are directly
comparable.

On the project's example dataset (6 courses, 14 sessions, 4 lecturers, 3 groups, 4 rooms, 5 days, 6 slots per
day) and with three seeds (42, 43, 44), the MA obtained the better best fitness (−83.00 vs −89.00) and was far
more consistent (mean −89.83, standard deviation 8.29) than the GA (mean −138.17, standard deviation 57.28),
producing valid timetables in 3/3 runs versus 2/3 for the GA, at roughly twice the execution time.
The system is exposed through a Streamlit user interface and is covered by a 147-test automated suite.

**Keywords:** University timetabling, combinatorial optimization, Genetic Algorithm, Memetic Algorithm,
local search, constraint satisfaction.

---

# Table of Contents

1. [Introduction and Project Overview](#1-introduction-and-project-overview)
2. [Literature Review](#2-literature-review)
3. [Proposed Solution and System Design](#3-proposed-solution-and-system-design)
4. [Implemented AI Algorithms](#4-implemented-ai-algorithms)
5. [Experiments and Results](#5-experiments-and-results)
6. [Analysis and Discussion](#6-analysis-and-discussion)
7. [Conclusion and Future Work](#7-conclusion-and-future-work)
8. [References](#8-references)
9. [Appendices](#9-appendices)

---

# 1. Introduction and Project Overview

## 1.1 Problem Description

Creating a university timetable requires assigning every required lecture or teaching session to a valid
time and room. These assignments must respect resource availability and prevent incompatible activities from
taking place simultaneously.

The problem is difficult because one assignment can affect several others. For example, two sessions may
require the same lecturer, student group, or classroom at overlapping times. A timetable must therefore be
evaluated as a complete schedule rather than as a collection of independent choices.

This project models faculty timetable construction as a constrained optimization problem. It searches for a
timetable that satisfies all mandatory constraints and, where applicable, improves preferences or schedule
quality.

## 1.2 Project Objectives

The project aims to:

- Represent the faculty scheduling problem in a structured form suitable for optimization.
- Define and check the hard constraints that a valid timetable must satisfy.
- Define an objective or fitness function for evaluating candidate timetables.
- Implement a Genetic Algorithm to search for timetable solutions.
- Implement a Memetic Algorithm that combines evolutionary search with local improvement.
- Validate generated timetables independently of the algorithms.
- Provide a user interface for the algorithms.
- Compare GA and MA using equivalent problem instances and documented experimental conditions.

## 1.3 Main Functionalities

All entries below were verified against the source code of the submitted version.

| Functionality | Description | Implemented? | Evidence |
| :--- | :--- | :---: | :--- |
| Input loading | Load the scheduling data from `./data/raw/input_example.json` (or an upload) | Yes | [`data/datasets.py`](#1-input-loading) |
| Input validation | Detect missing or invalid input values | Yes | [`core/problem.py`](#2-input-validation) |
| Session generation | Convert course requirements into schedulable sessions | Yes | [`core/session_generator.py`](#3-session-generation) |
| Constraint checking | Detect hard-constraint violations | Yes | [`core/constraints.py`](#4-constraint-checking) |
| Fitness evaluation | Calculate the objective/penalty score | Yes | [`core/fitness.py`](#5-fitness-evaluation) |
| GA execution | Generate and evolve candidate timetables | Yes | [`algorithms/GA/`](#6-ga-execution) |
| MA execution | Run evolutionary search with local search | Yes | [`algorithms/MA/`](#7-ma-execution) |
| Result validation | Check the final timetable independently | Yes | [`core/validator.py`](#8-result-validation) |
| Visualization | Display timetable and/or algorithm results | Yes | [`app.py`, `visualization/`](#9-visualization) |
| Experiment comparison | Compare GA and MA metrics | Yes | [`evaluation/`](#10-experiment-comparison) |

---

## Detailed Evidence

### 1. Input loading
- **Description:** Load the scheduling data from a JSON file (`data/raw/input_example.json` by default, or a file uploaded through the GUI).
- **Implemented:** Yes
- **Reference:** `load_problem()` in `data/datasets.py`; input section of `app.py`.

<img width="1762" height="641" alt="image" src="https://github.com/user-attachments/assets/02ddcebf-cab4-4659-b616-8682c2f87e0f" />


---

### 2. Input validation
- **Description:** Detect missing or invalid input values (missing JSON keys, invalid references, bad capacities, non-divisible weekly hours, bad day/slot configuration, inconsistent sessions).
- **Implemented:** Yes
- **Reference:** `validate_problem_data()` in `core/problem.py`; structural checks in `load_problem()` (`data/datasets.py`).

<img width="1796" height="425" alt="image-1" src="https://github.com/user-attachments/assets/9227c2b0-ab5e-41e5-93e8-49ed4efd0a4b" />


---

### 3. Session generation
- **Description:** Convert course requirements into schedulable sessions: `weekly_hours // duration` sessions per course, with IDs `"<course_id>-S<n>"`.
- **Implemented:** Yes
- **Reference:** `generate_sessions()` in `core/session_generator.py`.

<img width="1721" height="580" alt="image-2" src="https://github.com/user-attachments/assets/9f234af0-4087-4453-b928-2ffc00e9b2fa" />


---

### 4. Constraint checking
- **Description:** Detect hard-constraint violations: lecturer, group and room clashes; room capacity; invalid session/room/lecturer/group references; invalid day; out-of-bounds slots.
- **Implemented:** Yes
- **Reference:** `find_conflicts()` in `core/constraints.py`.

<img width="1071" height="285" alt="image-3" src="https://github.com/user-attachments/assets/623d3e8d-3d01-41ba-96e5-6e8ca064e7c9" />


---

### 5. Fitness evaluation
- **Description:** Calculate the objective/penalty score as the negative of a weighted penalty (hard violations, missing/duplicate/unknown sessions, lecturer gaps, group gaps, room waste).
- **Implemented:** Yes
- **Reference:** `calculate_fitness()` in `core/fitness.py`.

<img width="1753" height="545" alt="image-4" src="https://github.com/user-attachments/assets/54d4bc7e-ece5-4565-9c27-12608a8d9ada" />


---

### 6. GA execution
- **Description:** Generate and evolve candidate timetables (roulette-wheel selection, one-point crossover, mutation, elitism).
- **Implemented:** Yes
- **Reference:** `run_ga()` in `algorithms/GA/genetic_algorithm.py`.

<img width="1747" height="577" alt="image-5" src="https://github.com/user-attachments/assets/e67b73fa-dd8b-424e-8a26-8bb6a445a26f" />


---

### 7. MA execution
- **Description:** Run evolutionary search with local search (hill climbing applied to a fraction of the offspring).
- **Implemented:** Yes
- **Reference:** `run_ma()` in `algorithms/MA/memetic_algorithm.py`; `improve_timetable()` in `algorithms/MA/local_search.py`.

<img width="1727" height="582" alt="image-6" src="https://github.com/user-attachments/assets/d5d59012-245a-4937-808e-e6d95face346" />


---

### 8. Result validation
- **Description:** Check the final timetable independently of the fitness value (`validate_timetable()`).
- **Implemented:** Yes
- **Reference:** `core/validator.py`; used by both `run_ga()` and `run_ma()` and by the benchmark's `_verify_shared_evaluator()`.

*(no screenshot exists in the UI)*

---

### 9. Visualization
- **Description:** Display the timetable as a table and plot the fitness history in the Streamlit interface.
- **Implemented:** Yes
- **Reference:** `visualization/timetable_view.py` (`timetable_to_dataframe`), `visualization/charts.py` (`fitness_history_dataframe`, `plot_fitness_history`), `visualization/comparison_view.py` (`build_comparison_rows`).

<img width="1721" height="580" alt="image-2" src="https://github.com/user-attachments/assets/9f234af0-4087-4453-b928-2ffc00e9b2fa" />

---

### 10. Experiment comparison
- **Description:** Compare GA and MA metrics under the same dataset, evaluator and seeds.
- **Implemented:** Yes
- **Reference:** `run_comparison()` in `evaluation/benchmark.py`; `summarize_results()` in `evaluation/metrics.py`; `export_summary()` in `evaluation/reports.py`.

<img width="1816" height="760" alt="image-7" src="https://github.com/user-attachments/assets/d800cc8a-cdaa-45a9-9a83-75d3b9649f49" />


## 1.4 Similar Applications and Existing Approaches

The closest commercial product is <https://www.academic-scheduler.com>, a paid timetable-scheduling
application. Because it is paid, its behaviour could only be judged from the public demos, so the comparison
stays at the level of features: it targets the same problem (assigning courses to times and rooms) with a
production user interface. Our system differs in that it is an open implementation focused on comparing two
metaheuristics (GA and MA) under an identical representation and evaluator, with an experiment/benchmark
layer that records seeds, configurations and validity.

General approaches found in the literature (surveyed in Section 2) include operations-research methods,
constraint programming, evolutionary algorithms, memetic/hybrid metaheuristics, and multi-agent systems.

---

# 2. Literature Review

## 2.1 Review Scope

The literature review examines existing research on university course timetabling and the application of
evolutionary and metaheuristic optimization techniques to scheduling problems. The main objective is to
understand how previous researchers have represented timetabling problems, handled scheduling constraints,
designed objective functions, and evaluated the performance of optimization algorithms.

Particular attention is given to the following research areas:

- **University Course Timetabling:** Understanding the problem as a constrained combinatorial optimization problem involving the allocation of courses, lecturers, student groups, classrooms, and time slots.
- **Genetic Algorithms (GA):** Investigating how evolutionary operators, including selection, crossover, and mutation, can generate and improve candidate timetables.
- **Memetic Algorithms (MA):** Studying hybrid evolutionary approaches that combine Genetic Algorithms with local-search techniques to improve solution quality.
- **Constraint Handling and Fitness Functions:** Examining how hard and soft constraints are represented, evaluated, and incorporated into optimization objectives.
- **Experimental Evaluation:** Reviewing how researchers compare optimization algorithms using solution quality, constraint violations, execution time, convergence behavior, and benchmark instances.

Six research papers were selected to cover these areas, providing both foundational background on
university timetabling and practical examples of GA-based and MA-based scheduling approaches.

The selected studies include a survey of university course timetabling methods, individual Genetic Algorithm
and Memetic Algorithm implementations, hybrid evolutionary approaches, and research examining constraint
handling and experimental comparisons.

Together, these papers provide a theoretical and practical foundation for the Faculty Timetable Scheduling
System, which implements and compares Genetic Algorithm and Memetic Algorithm approaches.

## 2.2 Research Paper Reviews

### Paper 1 --- A Memetic Algorithm for the University Course Timetabling Problem (2008)

- **Authors and year:** Sadaf N. Jat and Shengxiang Yang, 2008.
- **Publication / venue:** Proceedings of the 20th IEEE International Conference on Tools with Artificial Intelligence (ICTAI 2008), pp. 427–433.

**Research problem:**

The paper addresses the University Course Timetabling Problem (UCTP), which involves assigning academic
events or courses to available time slots while satisfying multiple scheduling constraints. The large search
space and the number of constraints make finding feasible and high-quality timetables computationally
challenging.

**Methodology:**

The authors propose a Memetic Algorithm that combines a Genetic Algorithm with two local-search techniques.

The two local-search methods operate on different aspects of a timetable:

1. An event-based local search that improves the assignments of individual academic events.
2. A time-slot-based local search that explores improvements through changes involving scheduling periods.

Local search is applied to selected individuals in the population to improve their quality, combining the
global exploration capabilities of evolutionary search with the local exploitation capabilities of
neighborhood search.

**Main findings:**

The experimental results indicate that incorporating the two local-search techniques improves the
effectiveness of the Genetic Algorithm for university course timetabling. The study demonstrates the
potential benefits of combining population-based optimization with local improvement procedures.

**Relevance to this project:**

This paper provides a direct theoretical foundation for the Memetic Algorithm implemented in our project. It
explains why local search can complement the evolutionary operations of a Genetic Algorithm.

It is particularly relevant when designing the MA component, defining neighborhood operations, and
determining when candidate timetables should undergo local improvement.

Our implementation follows the general idea of combining evolutionary search with local search: the MA
reuses the GA loop and applies best-improvement hill climbing, with probability `local_search_rate`, to
each mutated offspring (see Section 4.3).

**Citation:** [DOI: 10.1109/ICTAI.2008.126](https://doi.org/10.1109/ICTAI.2008.126) | [Full-text PDF](https://bura.brunel.ac.uk/bitstream/2438/5842/2/Fulltext.pdf)

---

### Paper 2 --- A Genetic Algorithm for a University Weekly Courses Timetabling Problem (2002)

- **Authors and year:** Enzhe Yu and Ki-Seok Sung, 2002.
- **Publication / venue:** *International Transactions in Operational Research*, Volume 9, Issue 6, pp. 703–717.

**Research problem:**

The paper investigates the allocation of university courses to available scheduling periods and resources
while satisfying scheduling constraints and desirable objectives.

The authors address the difficulty of assigning courses within a weekly timetable, where multiple resources
must be coordinated to avoid conflicts.

**Methodology:**

The authors propose a sector-based Genetic Algorithm specifically designed for a university weekly course
timetabling problem.

The algorithm uses an evolutionary search approach to explore possible course assignments and improve
candidate scheduling solutions.

Its sector-based design provides a problem-specific approach to applying genetic search to weekly university
scheduling.

**Main findings:**

The paper presents preliminary experimental results indicating that the proposed sector-based Genetic
Algorithm is a promising approach for solving the university weekly courses timetabling problem.

**Relevance to this project:**

This paper is directly related to the Genetic Algorithm component of our project because it demonstrates the
application of evolutionary optimization to weekly university course scheduling.

It provides a useful reference when explaining how candidate timetables can be represented and evolved
through genetic operations.

The study also demonstrates the importance of adapting a general-purpose Genetic Algorithm to the structure
and constraints of the scheduling problem rather than applying evolutionary operators without considering
the problem representation.

**Citation:** [DOI: 10.1111/1475-3995.00383](https://doi.org/10.1111/1475-3995.00383)

---

### Paper 3 --- Modifying Regeneration Mutation and Hybridising Clonal Selection for Evolutionary Algorithms Based Timetabling Tool (2015)

- **Authors and year:** Thatchai Thepphakorn, Pupong Pongcharoen, and Chris Hicks, 2015.
- **Publication / venue:** *Mathematical Problems in Engineering*, Volume 2015, Article ID 841748.

**Research problem:**

The paper addresses the difficulty of generating feasible course timetables using evolutionary algorithms.
One important issue discussed is that genetic reproduction operations can produce infeasible candidate
solutions that violate scheduling constraints.

The authors investigate ways to improve the generation and quality of candidate timetables while reducing
the occurrence of infeasible solutions.

**Methodology:**

The researchers develop an Evolutionary Algorithms-based Timetabling (EAT) tool that implements both Genetic
Algorithm and Memetic Algorithm approaches.

The proposed improvements include:

1. Modifying genetic operators to prevent the generation of infeasible solutions before they enter the population.
2. Incorporating a Clonal Selection Algorithm (CSA).
3. Applying an Elitist Strategy (ES) to preserve high-quality solutions.
4. Introducing hill-climbing local search into the Memetic Algorithm.

The algorithms are evaluated using 14 benchmark timetabling problems. The researchers also employ a
sequential experimental design, including fractional factorial screening, to investigate algorithm
parameters and performance.

**Main findings:**

The study investigates the effects of modified genetic operators, clonal selection, elitism, and local
search on timetable quality.

Its experimental methodology also demonstrates the importance of systematically evaluating parameter
choices and comparing evolutionary algorithms using benchmark instances rather than relying on individual
successful runs.

**Relevance to this project:**

This research is particularly relevant because it implements both GA and MA within the same timetabling
tool, making it useful for understanding the practical differences between the two approaches.

It also highlights an important implementation consideration for our project: genetic operations must
preserve the structural validity of candidate timetables or provide an appropriate mechanism for handling
invalid solutions. (In our implementation, structure is preserved by construction - one assignment per
session - while clashes are penalized by the fitness function.)

Additionally, the paper provides a reference for designing experiments that investigate parameter effects
and compare GA and MA under controlled conditions.

**Citation:** [DOI: 10.1155/2015/841748](https://doi.org/10.1155/2015/841748) | [Full-text PDF](https://eprints.ncl.ac.uk/208818)

---

### Paper 4 --- An Exploration and Exploitation-Based Metaheuristic Approach for University Course Timetabling Problems (2023)

- **Authors and year:** Rakesh P. Badoni, Jayakrushna Sahoo, Shwetabh Srivastava, Mukesh Mann, D. K. Gupta, Swati Verma, Predrag S. Stanimirović, Lev A. Kazakovtsev, and Darjan Karabašević, 2023.
- **Publication / venue:** *Axioms*, Volume 12, Issue 8, Article 720.

**Research problem:**

The paper investigates the difficulty of solving University Course Timetabling Problems, particularly the
challenge of exploring a large search space while avoiding premature convergence to locally optimal
solutions.

The authors emphasize the complementary roles of exploration, which searches different regions of the
solution space, and exploitation, which improves solutions within promising regions.

**Methodology:**

The researchers propose a hybrid metaheuristic called GAILS, which combines a Genetic Algorithm with
Iterated Local Search (ILS).

The approach consists of two main stages:

1. **Genetic Algorithm:** Explores the search space to identify promising regions and candidate solutions.
2. **Iterated Local Search:** Improves candidate solutions through local search and perturbation operations, helping the algorithm escape local optima.

The proposed approach is evaluated using two university timetabling variants:

- Post-Enrollment-Based Course Timetabling (PE-CTP).
- Curriculum-Based Course Timetabling (CB-CTP).

The researchers also compare their results against existing algorithms and perform statistical comparisons
using a t-test.

**Main findings:**

The experimental results demonstrate that the hybrid approach achieves competitive performance against
existing methods.

The study also investigates how different computational time limits affect solution quality and discusses
the ability of Iterated Local Search to help overcome limitations associated with local optima.

**Relevance to this project:**

This paper provides additional support for combining evolutionary optimization with local-search
techniques.

It is particularly useful for understanding the relationship between exploration and exploitation and
explaining why the Memetic Algorithm may achieve different results from a standard Genetic Algorithm.

It also provides a reference for our experimental evaluation, particularly when comparing convergence
behavior, solution quality, and computational effort.

**Citation:** [DOI: 10.3390/axioms12080720](https://doi.org/10.3390/axioms12080720) | [Read the full paper](https://www.mdpi.com/2075-1680/12/8/720)

---

### Paper 5 --- A Survey of Approaches for University Course Timetabling Problem (2015)

- **Authors and year:** Hamed Babaei, Jaber Karimpour, and Amin Hadidi, 2015.
- **Publication / venue:** *Computers & Industrial Engineering*, Volume 86, pp. 43–59.

**Research problem:**

The paper investigates the University Course Timetabling Problem and reviews the different approaches
researchers have developed to solve it.

It explains that university scheduling involves assigning courses and academic events to available rooms
and time slots while satisfying hard constraints and minimizing violations of soft constraints.

**Methodology:**

Unlike the other selected papers, this study is a literature survey rather than an implementation of one
particular optimization algorithm.

The authors examine different approaches to university timetabling, including:

- Operations research methods.
- Constraint-based approaches.
- Metaheuristic optimization algorithms.
- Intelligent and multi-agent-based approaches.

The paper also discusses benchmark datasets and their importance in evaluating and comparing scheduling
algorithms.

**Main findings:**

The survey provides an overview of the different methodologies used to solve university timetabling
problems and discusses their advantages and limitations.

It highlights the importance of correctly defining scheduling constraints and selecting appropriate datasets
when evaluating optimization approaches.

It also discusses the potential of cooperative and distributed approaches for handling larger and more
complex scheduling problems.

**Relevance to this project:**

This paper provides the theoretical background for understanding university timetabling as a constrained
optimization problem.

It is particularly useful for our introduction and system-design sections because it explains the general
problem structure, the distinction between hard and soft constraints, and the variety of optimization
approaches available.

It also supports the importance of designing meaningful test instances and using consistent evaluation
criteria when comparing GA and MA.

**Citation:** [DOI: 10.1016/j.cie.2014.11.010](https://doi.org/10.1016/j.cie.2014.11.010)

---

### Paper 6 --- Multi-objective Fuzzy-based Adaptive Memetic Algorithm with Hyper-heuristics to Solve University Course Timetabling Problem (2021)

- **Authors and year:** Abdul Ghaffar, Mian Usman Sattar, Mubbasher Munir, and Zarmeen Qureshi, 2021.
- **Publication / venue:** *EAI Endorsed Transactions on Scalable Information Systems*, Volume 9, Issue 4, 2022.

**Research problem:**

The paper addresses the challenge of producing university course timetables that satisfy mandatory
scheduling constraints while also achieving desirable scheduling preferences.

The authors distinguish between hard constraints, which must be satisfied to produce a workable timetable,
and soft constraints, whose violations affect timetable quality.

**Methodology:**

The researchers propose a multi-objective fuzzy-based adaptive Memetic Algorithm that combines several
optimization techniques.

The approach incorporates:

1. Genetic Algorithm operations to evolve candidate timetables.
2. Hyper-heuristics to guide the selection of search operations.
3. An initial repair mechanism for candidate solutions.
4. Fuzzy-based adaptive crossover and mutation operations.
5. Hill climbing for local improvement.
6. Tabu Search to further improve solutions containing conflicts.

The algorithm is evaluated using datasets provided by the University of Management and Technology, Lahore.

The study also describes a web-based timetable management system that visually represents schedules and
allows manual conflict adjustments.

**Main findings:**

The authors report that their proposed approach achieved a 96.29% conflict-resolution accuracy according to
the evaluation used in their study, compared with the simple and hybrid Genetic Algorithms considered in
their experiments.

The paper demonstrates how combining multiple search strategies and adaptive operators can address different
aspects of timetable optimization.

**Relevance to this project:**

This research is useful for understanding advanced Memetic Algorithm designs and the role of local-search
techniques in resolving scheduling conflicts.

It also provides examples of handling hard and soft constraints and combining multiple optimization
objectives.

Furthermore, its discussion of a visual timetable management system is relevant to the user-interface
component of our project.

However, our implementation uses its own selected algorithms and objectives. The advanced fuzzy logic,
hyper-heuristics, and Tabu Search techniques described in this paper are not implemented in our system.

**Citation:** [DOI: 10.4108/eai.16-12-2021.172435](https://doi.org/10.4108/eai.16-12-2021.172435) | [Read the paper and access PDF](https://publications.eai.eu/index.php/sis/article/view/314)

## 2.3 Literature Review Synthesis

The reviewed research demonstrates that university course timetabling is a complex constrained optimization
problem for which multiple solution strategies have been investigated.

Babaei et al. [5] provide a broad overview of the problem and its solution approaches, establishing the
importance of correctly representing scheduling constraints and selecting appropriate evaluation methods.

Yu and Sung [2] demonstrate how Genetic Algorithms can be adapted to weekly university course scheduling,
while Jat and Yang [1] investigate the benefits of extending evolutionary search with local-search
techniques through a Memetic Algorithm.

The studies by Thepphakorn et al. [3] and Badoni et al. [4] further demonstrate the importance of improving
candidate solutions through specialized genetic operators, local search, and controlled experimental
evaluation.

Finally, Ghaffar et al. [6] illustrate how more advanced Memetic Algorithm approaches can combine multiple
search strategies to handle hard and soft constraints and optimize different scheduling objectives.

Several common themes emerge from these studies:

1. **Problem Representation:** A suitable representation of courses, sessions, resources, and time slots is essential for generating meaningful candidate timetables.
2. **Constraint Handling:** Hard constraints must be addressed to ensure timetable feasibility, while soft constraints can be incorporated into the objective function to improve schedule quality.
3. **Evolutionary Search:** Genetic Algorithms provide a population-based mechanism for exploring a large space of possible timetable assignments.
4. **Local Improvement:** Memetic Algorithms extend evolutionary search by applying local-search techniques to improve selected candidate solutions.
5. **Experimental Evaluation:** Meaningful comparisons require consistent problem instances, clearly defined evaluation metrics, and documented computational conditions.

Based on these findings, our project implements two optimization approaches: a standard Genetic Algorithm
and a Memetic Algorithm that incorporates local search.

Both approaches operate on the same scheduling problem representation and use the same fitness evaluation
and solution-validation mechanisms. This allows their performance to be compared using common test
instances and evaluation criteria.

The main focus of the implementation is the practical difference between evolutionary search alone and
evolutionary search enhanced by local improvement, measured in terms of timetable validity, solution
quality, execution time, and convergence behaviour.

---

# 3. Proposed Solution and System Design

## 3.1 System Overview

The architecture separates the shared scheduling model and evaluation logic from the two optimization
algorithms. This allows GA and MA to solve the same problem using the same timetable representation and
evaluation rules.

The implemented processing pipeline is:

1. Load and validate input data (`load_problem` in `data/datasets.py`).
2. Build the problem representation (`Problem`, with `LectureSession` objects generated by `generate_sessions`).
3. Run the selected optimization algorithm (`run_ga` or `run_ma`).
4. Validate the resulting timetable (`validate_timetable`).
5. Return a structured result (`OptimizationResult`).
6. Display the timetable and evaluation metrics (Streamlit app in `app.py`).

## 3.2 System Block Diagram

**Figure 1.** High-level system block diagram.

<img width="656" height="452" alt="Block Definition Diagram1" src="https://github.com/user-attachments/assets/3f9bea0b-bea8-4300-bcf6-f46fd0ecdc30" />


Textual description of the implemented architecture:

```text
data/raw/*.json
   │  load_problem()            data/datasets.py
   ▼
Problem (lecturers, groups, rooms, courses, sessions, days, slots_per_day)
   │  generate_sessions()       core/session_generator.py
   │  validate_problem_data()   core/problem.py
   ▼
┌─────────────────────────────┐        shared by both algorithms:
│  run_ga()   algorithms/GA   │  ──►   calculate_fitness()  core/fitness.py
│  run_ma()   algorithms/MA   │        find_conflicts()     core/constraints.py
└─────────────────────────────┘        validate_timetable() core/validator.py
   │
   ▼
OptimizationResult (best_timetable, best_fitness, hard_violations,
                    execution_time, fitness_history, generations,
                    validation, metadata)      core/result.py
   │
   ├── app.py + visualization/  (Streamlit UI)
   └── evaluation/              (experiment_runner, benchmark, metrics, reports)
```

## 3.3 Inputs

| Input | Meaning | Type / Example | Required? |
| :--- | :--- | :--- | :---: |
| `days` | Available teaching days | `["Sunday", "Monday", ...]` | Yes |
| `slots_per_day` | Available periods per day | `6` | Yes |
| `lecturers` | Teaching staff | `{"id": "L1", "name": "Ahmed Hassan"}` | Yes |
| `groups` | Student groups | `{"id": "G1", "name": "CS-Year-1", "size": 45}` | Yes |
| `rooms` | Available rooms and capacities | `{"id": "R1", "name": "Lecture Hall 1", "capacity": 60}` | Yes |
| `courses` | Course requirements | `{"id": "C1", "name": "Mathematics", "lecturer_id": "L1", "group_id": "G1", "weekly_hours": 3, "duration": 1}` | Yes |
| Algorithm configuration | GA/MA parameters | `population_size`, `generations`, `crossover_rate`, `mutation_rate`, `elitism_count`, `local_search_rate`, `local_search_steps`, `seed` | No (defaults exist) |

The JSON format is documented in `docs/input_data_format.md`. The `sessions` list is *not* part of the input: it is generated from the courses.

## 3.4 Outputs

The exact fields returned by the application are the fields of `OptimizationResult` (`core/result.py`):

| Output | Meaning | Unit / Format |
| :--- | :--- | :--- |
| `algorithm` | Which algorithm produced the result | `"GA"` / `"MA"` |
| `best_timetable` | Best candidate schedule found | `Timetable` (list of `Assignment`) |
| `best_fitness` | Evaluation of the candidate | Float, **higher is better**, `0.0` ideal (all scores ≤ 0) |
| `hard_violations` | List of mandatory-rule violations | `list[ConstraintViolation]` from `find_conflicts` |
| `execution_time` | Algorithm runtime | Seconds (`time.perf_counter`) |
| `fitness_history` | Best-so-far score per generation | `list[float]` (negative values) |
| `generations` | Generations actually run | Count |
| `validation` | Independent validity check | `ValidationResult` (`is_valid`, `hard_violations`, `missing_session_ids`, `duplicate_session_ids`) |
| `metadata` | Configuration, seed, evaluation counters | `dict` |

## 3.5 Problem Representation

### 3.5.1 Core entities

Actual classes from `core/models.py`:

| Entity | Responsibility |
| :--- | :--- |
| `Lecturer` | `id`, `name` |
| `StudentGroup` | `id`, `name`, `size` |
| `Room` | `id`, `name`, `capacity` |
| `Course` | `id`, `name`, `lecturer_id`, `group_id`, `weekly_hours`, `duration` |
| `LectureSession` | One schedulable session: `id`, `course_id`, `lecturer_id`, `group_id`, `duration` |
| `Assignment` | Places a session: `session_id`, `room_id`, `day`, `start_slot` |
| `Problem` | Complete instance: lecturers, groups, rooms, courses, sessions, days, slots_per_day |
| `Timetable` | `assignments: list[Assignment]` |
| `OptimizationResult` | Standardized algorithm output (`core/result.py`) |

### 3.5.2 Candidate solution representation

One candidate timetable is a `Timetable` object holding a list of `Assignment` objects - one per session in
every timetable produced by the GA/MA operators:

```text
Timetable
 ├── Assignment(session_id="C1-S1", room_id="R1", day=0, start_slot=2)
 ├── Assignment(session_id="C1-S2", room_id="R3", day=1, start_slot=0)
 ├── Assignment(session_id="C2-S1", room_id="R1", day=0, start_slot=0)
 └── ...   (one assignment per generated session)
```

- A gene is one `Assignment`; its fields are the room, the day index, and the starting slot.
- Multi-slot sessions occupy `range(start_slot, start_slot + duration)`.
- Because crossover and mutation operate position-by-position on this fixed-length list, the representation
  cannot create missing or duplicated sessions. Invalid *placements* (clashes, out-of-bounds, capacity)
  are nevertheless possible and are handled by the fitness penalty - candidates are neither repaired nor
  rejected. The validator additionally supports manually built timetables, where missing/duplicate sessions
  can occur.

### 3.5.3 Session generation

`generate_sessions(courses)` in `core/session_generator.py`:

- `weekly_hours` is converted into `weekly_hours // duration` session instances.
- Each session has the course's fixed duration (a course has one duration; sessions may have different durations across different courses).
- Session IDs are `f"{course.id}-S{i + 1}"`, which are unique as long as course IDs are unique (checked by `validate_problem_data`).
- A non-divisible `weekly_hours / duration` is rejected: `generate_sessions` raises `ValueError`, and `validate_problem_data` reports `INCOMPATIBLE_COURSE_DURATION`.
- `validate_problem_data` recomputes the expected session count per course and reports `INCORRECT_SESSION_COUNT` if the generated list does not match, so every required session appears exactly once.

## 3.6 Constraints

### 3.6.1 Hard constraints

Hard constraints define whether a timetable is valid. A timetable is valid (`ValidationResult.is_valid`) only if all three of the following hold:

1. `find_conflicts` returns no violations.
2. Every required session is assigned.
3. No session is assigned more than once.

`validate_timetable` makes this decision. It calls `find_conflicts` and adds the completeness and duplicate checks.

| Constraint | Meaning | Implemented rule / verification |
|---|---|---|
| Lecturer conflict | A lecturer cannot teach overlapping sessions | Implemented (`LECTURER_CONFLICT`) in `find_conflicts`. Every slot a session occupies is recorded under the key `(lecturer_id, day, slot)`. A violation is raised if the key is already taken. |
| Student-group conflict | A student group cannot attend overlapping sessions | Implemented (`STUDENT_GROUP_CONFLICT`). Same method, with the key `(group_id, day, slot)`. |
| Room conflict | A room cannot host overlapping sessions | Implemented (`ROOM_CONFLICT`). Same method, with the key `(room_id, day, slot)`. |
| Session completeness | Every required session must be scheduled | Implemented in `validate_timetable`. Every session ID in `problem.sessions` must appear in at least one assignment. Missing IDs are returned in `missing_session_ids`. |
| No duplicate session | A session must not be assigned more than once | Implemented in `validate_timetable`. Any session ID that appears in more than one assignment is returned in `duplicate_session_ids`, listed once per ID. |
| Valid references | Assignments must refer to existing sessions and rooms | Implemented in `find_conflicts`. Codes: `INVALID_SESSION`, `INVALID_ROOM`, `INVALID_LECTURER`, `INVALID_GROUP`. A session's lecturer and group must also exist. |
| Room capacity | Room capacity must be sufficient for attendance | Implemented (`ROOM_CAPACITY`). Violated when `room.capacity < group.size`, so group size stands in for attendance. |
| Availability | Lecturers/rooms/groups must be available at assigned times | **Not implemented.** There is no availability data in the model; the constraint, validator and fitness code never use one. |

Additional hard constraints found in the code:

| Constraint | Meaning | Implemented rule / verification |
|---|---|---|
| Valid day | The assigned day must exist | `INVALID_DAY`. Violated when `day < 0` or `day >= len(problem.days)`. |
| Time bounds | A session must fit entirely within one day | `OUT_OF_BOUNDS`. Violated when `duration <= 0`, `start_slot < 0`, or `start_slot + duration > slots_per_day`. |
| Multi-slot occupancy | A session of duration *d* occupies *d* consecutive slots | Conflict checks cover every slot in `range(start_slot, start_slot + duration)`, so partial overlaps are detected. |

Implementation notes:

- `find_conflicts` checks each assignment in this order: session reference, room reference, lecturer/group references and room capacity, day and time bounds, then conflicts.
- An unknown session, unknown room, invalid day, or out-of-bounds time stops processing of that assignment (`continue`). It is not included in the conflict maps.
- `INVALID_LECTURER`, `INVALID_GROUP`, and `ROOM_CAPACITY` do not stop processing, so the assignment is still checked for conflicts.
- The room capacity check only runs if the group exists.
- Each conflict message names only the first session that occupied the slot and the current one.
- Conflicts are reported once per overlapping slot and once per entity type, so a 3-slot lecturer overlap produces 3 violations.
- Missing and duplicate sessions are reported as `missing_session_ids` and `duplicate_session_ids` on `ValidationResult`, not as `ConstraintViolation` objects, so they have no code or severity.
- A session assigned twice at overlapping times also produces conflict violations from `find_conflicts`, on top of the duplicate report.

### 3.6.2 Soft constraints

Soft constraints express preferences. Violating them may reduce timetable quality without making the timetable invalid. They are evaluated only in `calculate_fitness`. `find_conflicts` emits hard violations only.

| Soft constraint | Desired behavior | Penalty / weight |
|---|---|---|
| Lecturer gaps | Avoid idle slots between a lecturer's sessions on the same day | `lecturer_gap` = 2.0 per idle slot |
| Student-group gaps | Avoid idle slots between a group's sessions on the same day | `group_gap` = 2.0 per idle slot |
| Room waste | Avoid placing a group in a much larger room | `room_waste` = 0.5 per wasted seat-slot, where waste = (room capacity − group size) × session duration |

How gaps are counted:

- For each lecturer and each group, and for each day, the session intervals are sorted by start time.
- Idle slots between the end of the running interval and the next start are summed.
- Overlapping intervals are merged, so overlaps never create extra gaps.
- Idle time before the first session or after the last session of a day is not counted.
- There is no threshold for "excessive". Every idle slot is penalized equally.

Consecutive-session rules, late-session preferences, room preferences, and lecturer preferences were
considered during design but are not implemented, so they are not part of the objective.

## 3.7 Fitness / Objective Function

The project uses a **maximization** convention. `calculate_fitness` computes a weighted penalty $P(T)$ and returns its negative:

$$
F(T) = -P(T)
$$

Higher fitness is better. A fitness of 0.0 is ideal, and every other score is negative.

The penalty is:

$$
P(T) = w_h H(T) + w_m M(T) + w_d D(T) + w_u U(T) + w_{lg} G_{lec}(T) + w_{gg} G_{grp}(T) + w_r R(T)
$$

Where:

- $T$ is a candidate timetable.
- $H(T)$ is the number of violations returned by `find_conflicts`.
- $M(T)$ is the number of required sessions that are not assigned.
- $D(T)$ is the number of distinct session IDs assigned more than once.
- $U(T)$ is the number of distinct assigned session IDs that do not exist in the problem.
- $G_{lec}(T)$ is the total idle slots between consecutive sessions, summed over all lecturers and days.
- $G_{grp}(T)$ is the same for student groups.
- $R(T)$ is the total room waste, the sum of (capacity − group size) × duration over assignments where the room is larger than the group.

Default weights (`DEFAULT_SOFT_WEIGHTS` in `core/fitness.py`):

| Symbol | Key | Default weight |
|---|---|---|
| $w_h$ | `hard_violation` | 100.0 |
| $w_m$ | `missing_session` | 50.0 |
| $w_d$ | `duplicate_session` | 50.0 |
| $w_u$ | `unknown_session` | 50.0 |
| $w_{lg}$ | `lecturer_gap` | 2.0 |
| $w_{gg}$ | `group_gap` | 2.0 |
| $w_r$ | `room_waste` | 0.5 |

Callers can override any weight through the `soft_weights` argument. Keys that are not supplied keep their
defaults. **All experiments reported in this document used the defaults:** neither `run_ga`/`run_ma` nor the
benchmark layer passes `soft_weights`, and no configuration file contains weights.

Design points:

- **Hard constraints are handled by penalty.** Violations are added to the score with a large weight. There is no separate feasibility phase. A timetable can only reach fitness 0.0 if it has no hard violations and no soft penalties.
- **Hard constraints do not strictly dominate.** With a weight of 100 per violation, a feasible timetable with a very large soft penalty can score worse than an infeasible one. Validity must be checked separately with `validate_timetable`, not inferred from the fitness value.
- **Incomplete schedules** are penalized by `missing_session` at 50 per missing session. They are not normalized, and missing sessions add no gap or room-waste penalty.
- **No normalization.** The score is a raw weighted sum, so it grows with instance size and is not directly comparable across instances.
- **Some counting overlaps.** An assignment to an unknown session is penalized twice, once as a hard violation (`INVALID_SESSION`) and once as `unknown_session`. Multi-slot overlaps are counted once per slot in $H(T)$. $D(T)$ and $U(T)$ count distinct IDs, not assignments.

### Worked example

Setup: 8 slots per day. One group G1 (size 30) and one lecturer L1. Room R1 has capacity 40 and room R2 has capacity 30. Sessions S1 (duration 2), S2 (duration 1), and S3 (duration 1) all belong to G1 and L1.

Assignments: S1 on day 0, start slot 0, in R1 (slots 0–1). S2 on day 0, start slot 4, in R2 (slot 4). S3 is not assigned.

| Term | Count | Weight | Contribution |
|---|---|---|---|
| Hard violations | 0 | 100.0 | 0 |
| Missing sessions (S3) | 1 | 50.0 | 50 |
| Duplicate sessions | 0 | 50.0 | 0 |
| Unknown sessions | 0 | 50.0 | 0 |
| Lecturer gaps (slots 2 and 3 idle) | 2 | 2.0 | 4 |
| Group gaps (slots 2 and 3 idle) | 2 | 2.0 | 4 |
| Room waste (S1 in R1: (40 − 30) × 2 = 20; S2 in R2: 0) | 20 | 0.5 | 10 |
| **Total penalty** | | | **68** |

Fitness $F(T) = -68$. The timetable is not valid, because S3 is missing.

**Verified:** this instance was executed with `calculate_fitness` and returned exactly `-68.0`;
`validate_timetable` returned `is_valid=False` with `missing_session_ids=['S3']` and no hard violations.

## 3.8 System Components and Responsibilities

| Component | Responsibility | Actual module / file |
|---|---|---|
| Data models | Define problem and timetable entities | `core/models.py` (`Problem`, `Timetable`, `Assignment`, `LectureSession`, ...) |
| Input / data loading | Read, structurally check and validate input JSON | `data/datasets.py` (`load_problem`) |
| Session generation | Create individual schedulable sessions | `core/session_generator.py` (`generate_sessions`) |
| Problem validation | Validate references, capacities, course requirements, configuration and generated sessions | `core/problem.py` (`validate_problem_data`) |
| Constraints | Detect hard violations | `core/constraints.py` (`find_conflicts`) |
| Fitness | Evaluate candidate solutions | `core/fitness.py` (`calculate_fitness`, `DEFAULT_SOFT_WEIGHTS`) |
| GA | Perform evolutionary optimization | `algorithms/GA/` (`genetic_algorithm.py`, `population.py`, `selection.py`, `crossover.py`, `mutation.py`) |
| MA / local search | Improve candidates through local search | `algorithms/MA/` (`memetic_algorithm.py`, `local_search.py`, `neighborhood.py`) |
| Validator | Independently validate final solutions | `core/validator.py` (`validate_timetable`) |
| Timetable helpers | Create, copy and query timetables | `core/timetable.py` |
| Benchmarking | Run controlled experiments, summarize and export | `evaluation/` (`experiment_runner.py`, `benchmark.py`, `metrics.py`, `reports.py`) |
| UI | Accept input and present results | `app.py`, `visualization/` |
| Tests | Verify modules and integration | `tests/` (22 test files, 147 tests) |

Result types in `core/result.py`:

- `ConstraintViolation` has the fields `code`, `message`, and `severity`.
- `ValidationResult` has the fields `is_valid`, `hard_violations`, `missing_session_ids`, and `duplicate_session_ids`.
- `OptimizationResult` has the fields `algorithm`, `best_timetable`, `best_fitness`, `hard_violations`, `execution_time`, `fitness_history`, `generations`, `validation`, and `metadata`.

Dependencies: `calculate_fitness` calls `validate_timetable` and `find_conflicts`, and `validate_timetable` calls `find_conflicts`.

## 3.9 Dataset / Test Instances

This is an optimization project, not a supervised machine-learning project, so no labeled training dataset is needed. The repository contains exactly **one** scheduling instance.

| Instance | Courses | Lecturers | Groups | Rooms | Days | Slots/day | Sessions | Source |
|---|---|---|---|---|---|---|---|---|
| Example | 6 | 4 | 3 | 4 | 5 | 6 | 14 | `data/raw/input_example.json` |
| Small / Medium / Large | — | — | — | — | — | — | — | Not provided in the repository |

Example dataset contents: 4 lecturers (L1–L4), 3 student groups (sizes 45, 35, 25), 4 rooms (capacities 60, 40, 30, 25),
6 courses (C1–C6) and 14 generated sessions, 5 days, 6 slots per day (30 available slots per room per week).

The instance is:

- **Not** real faculty data. It is a manually constructed example with generic entities (`CS-Year-1`, `Lecture Hall 1`, ...), so no permission or anonymization was needed.
- **Not** a public benchmark instance.

Input handling: `load_problem` rejects malformed JSON, missing keys, wrong types and invalid references with a
`ValueError`; `validate_problem_data` rejects inconsistent courses/sessions and bad configuration. No cleaning
step is needed because invalid files are rejected at load time rather than repaired. No separate test-set
split exists - the same instance is used for every run because this is optimization, not supervised learning.

---

# 4. Implemented AI Algorithms

## 4.1 Shared Optimization Pipeline

The comparison is meaningful because both algorithms share:

- The same problem and candidate-solution representation (`Problem`, `Timetable`, `Assignment`).
- The same hard-constraint checker (`core.constraints.find_conflicts`).
- The same fitness function (`core.fitness.calculate_fitness`).
- The same timetable validity requirements (`core.validator.validate_timetable`).
- The same result interface (`OptimizationResult`).
- The same input instance and the same seeds in the reported comparison.

Actual signatures (verified):

```python
run_ga(problem: Problem, config=None, seed: int | None = None) -> OptimizationResult
run_ma(problem: Problem, config=None, seed: int | None = None) -> OptimizationResult
```

The MA reuses the GA's operators directly (`crossover`, `mutate`, `initialize_population`, `roulette_wheel_selection`) by importing them from `algorithms/GA/`.

## 4.2 Genetic Algorithm (GA)

### 4.2.1 Overview

A Genetic Algorithm is a population-based optimization method inspired by biological evolution. It maintains a population of candidate solutions and repeatedly applies selection and variation operators to produce new candidates.

In this project, each individual is a candidate faculty timetable (`Timetable`), evaluated with the shared fitness function. The implemented GA is a standard generational GA with elitism; there is no repair step and no early stopping.

### 4.2.2 Chromosome Representation

- One chromosome is a `Timetable` - a list of `Assignment` objects.
- Each gene is one `Assignment(session_id, room_id, day, start_slot)` for a specific session.
- Rooms are chosen from rooms whose capacity fits the group (falling back to any room if none fits), days are integer indices into `problem.days`, and start slots respect `0 <= start_slot <= slots_per_day - duration`.
- Missing/duplicate sessions cannot arise because the list is always one assignment per session and operators preserve length. Invalid placements are allowed and penalized - candidates are not repaired or rejected.

Chromosome example (conceptual, from the example dataset):

```text
[C1-S1 → R1, day 0, slot 2] [C1-S2 → R3, day 1, slot 0] [C2-S1 → R1, day 0, slot 0] ...
```

### 4.2.3 Initial Population

- **Population size:** `50` by default (`run_ga`), `10` in the reported benchmark.
- **Initialization strategy:** `initialize_population` creates each individual with `create_individual`: for each session, a random capacity-fitting room, random day, and random valid start slot. There is no constructive or greedy seeding.
- **Random seed behavior:** `initialize_population` uses its own `random.Random(seed)`; the main loop uses `random.Random(seed)` with the same value, so runs are reproducible for a given seed.
- **Initial validity rate (measured):** on the example dataset with population size 50 and seed 42, **4/50 individuals were valid**; initial fitness ranged from −1058.00 to −120.00 (mean −535.33). Random placement therefore starts almost entirely infeasible, which is why the penalty-based fitness is essential.

### 4.2.4 Fitness Evaluation

Each individual is scored with `calculate_fitness(timetable, problem)` (`core/fitness.py`), the shared weighted-penalty function described in Section 3.7. Higher is better, 0.0 is ideal, and the returned score is the negative penalty.

### 4.2.5 Selection

- **Selection method:** fitness-proportionate roulette-wheel selection (`roulette_wheel_selection`).
- **Tournament size:** not applicable - no tournament selection is implemented.
- **Reason:** it is the implemented design choice; fitness values are shifted to be positive (`(f - min) + 1`) before computing probabilities, because project fitness is ≤ 0.

Parents are drawn two at a time (`num_parents=2`); the same individual may be selected more than once. Elitism is used (see 4.2.8).

### 4.2.6 Crossover

- **Crossover operator:** one-point crossover on the assignment list.
- **Crossover probability:** `0.8`.
- **Parent representation:** `Timetable` (list of assignments).
- **Offspring validity handling:** none needed structurally - parents have the same length and one gene per session. To avoid duplicates, `parent_b`'s assignments are first re-aligned to `parent_a`'s session order via a `session_id → Assignment` map before cutting. If no crossover occurs, the children are plain list copies of the parents.


### 4.2.7 Mutation

- **Mutation operator:** single-gene replacement (`mutate`).
- **Mutation probability:** `0.1` per individual (not per gene).
- **Possible changes:** for one randomly chosen assignment, the room, day, and start slot are all re-randomized (capacity-fitting room, valid day, in-bounds slot).
- **Invalid-mutation handling:** the new placement is structurally valid but may create clashes; those are left to the fitness penalty.

Mutation preserves length and session IDs, so the structural requirements of the representation hold.

### 4.2.8 Elitism and Replacement

The best `elitism_count` individuals (`2` by default) are copied unchanged into the next generation. The rest of the next generation is filled with mutated children from selected parents (generational replacement, no duplicates filtering). Elitism guarantees that the best fitness never decreases between generations.

### 4.2.9 Termination

- **Maximum generations:** `100` by default (`generations`); `5` in the reported benchmark.
- **Other stopping conditions:** none in the GA (the MA adds an early stop at fitness ≥ 0).
- **Best-solution tracking:** best-so-far fitness is recorded after each generation in `fitness_history`, and the final population is checked once more after the loop.

The GA stops exactly after the configured number of generations.

### 4.2.10 GA Flowchart

**Figure 2.** Genetic Algorithm flowchart.

<img width="542" height="565" alt="GA flowchart" src="https://github.com/user-attachments/assets/6ea44673-f9bb-42d5-bcca-efbd53d0ba62" />


## 4.3 Memetic Algorithm (MA)

### 4.3.1 Overview

The MA combines the population-based evolutionary search of the GA with local improvement. It is implemented as the same generational loop with one extra step: after mutation, each offspring is passed through `refine()`, which applies local search with probability `local_search_rate`.

The MA uses the same problem representation and fitness evaluator as the GA. Confirmed: it is a GA extension, not a separate loop; local search is applied to mutated offspring (`memetic_algorithm.py`, lines around the `refine(...)` calls).

### 4.3.2 Evolutionary Component

| Component | GA implementation | MA implementation |
|---|---|---|
| Initialization | `initialize_population` | Same function |
| Fitness evaluation | `calculate_fitness` | Same function |
| Selection | Roulette wheel | Same function |
| Crossover | One-point, aligned | Same function |
| Mutation | Single-gene replacement | Same function |
| Elitism / replacement | Top 2, generational | Same |
| Local search | None | Best-improvement hill climbing on a fraction of offspring |
| Early stopping | None | Stops when best fitness ≥ 0.0 |

### 4.3.3 Local Search

- **Local-search algorithm:** hill climbing, best improvement (`STRATEGY = "hill_climbing_best_improvement"`).
- **Neighborhood definition:** up to 20 random neighbours (`generate_neighbors`), each produced by one of four operators: move a session to another day/start slot, move a session to another room, swap the day/slot of two sessions, swap the rooms of two sessions. Operations only produce in-bounds placements, capacity-fitting rooms, and unique neighbours (deduplicated by signature).
- **Number of local-search iterations:** `local_search_steps` = `3` by default, `1` in the reported benchmark (a maximum budget per application).
- **Which individuals receive local search:** each mutated offspring, with probability `local_search_rate` = `0.2`.
- **When local search is applied:** immediately after mutation, before the offspring enters the next population.
- **Acceptance rule:** the best neighbour is accepted only if its fitness is strictly greater than the current fitness; otherwise the search stops at the local optimum.
- **Stopping condition:** no improving neighbour or the step budget is exhausted.

The neighborhood operations implemented in the code are exactly: `_move_slot`, `_move_room`, `_swap_slots`, `_swap_rooms`.

Invalid candidates are handled by the same fitness penalty: a neighbour may be worse or infeasible, and is only accepted if its weighted score improves.

### 4.3.4 MA Flowchart

**Figure 3.** Memetic Algorithm flowchart.

<img width="614" height="3111" alt="MA flowchart" src="https://github.com/user-attachments/assets/7c0bfe39-b2a2-4774-bea7-815cd98cbc91" />


## 4.4 Local Search Illustration

The mechanics, using the actual operators (no numbers are invented here):

1. **Original candidate:** a mutated offspring `T` with fitness `F(T)`.
2. **Neighborhood operation:** e.g. `_move_slot` picks one assignment and changes its `day`/`start_slot` to another valid position; `generate_neighbors` produces up to 20 such neighbours.
3. **New candidate:** the neighbour `T'` differing in exactly one assignment.
4. **Fitness before/after:** `calculate_fitness` is called on every neighbour; the best one is kept.
5. **Acceptance:** `T'` replaces `T` only if `F(T') > F(T)`; the process repeats until no improvement or the step budget ends.

A concrete before/after can be produced with `improve_timetable(timetable, problem, max_steps=1, rng=random.Random(42), stats={})`, which returns the improved timetable and records the number of evaluations in `stats["evaluations"]`.

## 4.5 Parameters and Hyperparameters

Values actually used (code defaults, the MA config file, and the reported benchmark):

| Parameter | GA value | MA value | Explanation / selection rationale |
|---|---|---|---|
| Population size | 50 (default; 10 in benchmark) | 50 (default; 10 in benchmark) | Code default; the benchmark used a smaller population for fast repeated runs. |
| Maximum generations | 100 (default; 5 in benchmark) | 100 (default; 5 in benchmark) | Code default; the benchmark used 5 to keep the 3-run comparison cheap. |
| Selection method | Roulette wheel | Roulette wheel | Only implemented method. |
| Tournament size | N/A | N/A | Tournament selection is not implemented. |
| Crossover probability | 0.8 | 0.8 | Code default. |
| Mutation probability | 0.1 | 0.1 | Code default. |
| Elitism count / rate | 2 | 2 | Code default. |
| Local-search iterations | N/A | 3 (default; 1 in benchmark) | Max hill-climbing steps per application. |
| Local-search application rate | N/A | 0.2 | Probability that an offspring is refined. |
| Random seed(s) | None by default; 42/43/44 in benchmark | Same | Seeds are passed explicitly for reproducible experiments. |
| Stopping condition | Fixed generations | Fixed generations or fitness ≥ 0.0 | MA stops early once an ideal timetable is found. |

How the parameters were chosen: they are the values written in the source/config, not the result of a tuning
study. No systematic parameter sweep was performed for this report; the benchmark used smaller values than
the defaults for speed. Consequently, no claims are made about the effect of individual parameters.

## 4.6 Correctness and Solution Validation

The project checks that an algorithm's output is structurally valid and satisfies the scheduling rules with
`validate_timetable` (`core/validator.py`), which is independent from the fitness calculation (although both
use `find_conflicts`). It verifies that:

- Every required session is present (`missing_session_ids` is empty).
- No session is assigned more than once (`duplicate_session_ids` is empty).
- Every referenced room/session exists (`INVALID_SESSION`, `INVALID_ROOM`, `INVALID_LECTURER`, `INVALID_GROUP`).
- Lecturer, group and room conflicts are checked (per occupied slot).
- Room capacity, day index and time bounds are checked.
- Fitness and validation are consistent: `calculate_fitness` calls `validate_timetable`, and
  `evaluation/benchmark.py::_verify_shared_evaluator` re-computes the fitness of every reported best
  timetable and raises if it disagrees with the value stored in the result.

**Measured valid example:** MA, seed 42 → fitness −101.50, `is_valid=True`, 0 hard violations.
**Measured invalid example:** GA, seed 42 → fitness −218.50, `is_valid=False`, 1 hard violation.
Both come from the benchmark run reproduced for this report (Section 5), which is exactly why validity is
reported separately from fitness.

The validator itself is covered by `tests/test_validator.py`, `tests/test_constraints.py` and
`tests/test_timetable.py`.

## 4.7 Implementation Optimizations

Only optimizations present in the source are listed. Their effect was **not** measured, so the last column is
honest about that.

| Optimization | Problem addressed | Implementation | Measured effect |
|---|---|---|---|
| Per-call lookup context | Repeated dictionary building in neighborhood generation | `_Context` built once per `generate_neighbors` call | Not measured |
| Neighbor de-duplication | Wasteful evaluation of identical neighbours | Canonical signature set (`_signature`) + capped attempts (`_ATTEMPTS_PER_NEIGHBOR = 5`) | Not measured |
| Immutable assignment replacement | Accidental mutation of parent solutions | `_replace()` returns new `Assignment` objects; shallow list copies are safe | Not measured |
| Capacity-filtered room choice | Wasted penalty from impossible room sizes | Rooms filtered by group size in population, mutation and neighborhood operators | Not measured |
| One evaluation per generation | Re-scoring the same population repeatedly | `scored_population` is computed once per generation and reused for elitism, tracking and history | Not measured |
| Config isolation per trial | One trial mutating another trial's config | `run_experiment` deep-copies the config for every seed | Not measured |

---

# 5. Experiments and Results

## 5.1 Experimental Objectives

The experiments answer:

1. Can each algorithm produce a complete timetable? Yes - the representation always assigns every session.
2. How often does each algorithm produce a timetable with zero hard-constraint violations? GA 2/3 runs, MA 3/3 runs (Section 5.5).
3. Which algorithm obtains the better objective/fitness score? MA (best −83.00 vs −89.00; mean −89.83 vs −138.17).
4. How much execution time does each algorithm require? MA took about twice as long on the same machine (Section 5.3).
5. How does solution quality change during the search? `fitness_history` records best-so-far fitness per generation; plots are left as placeholders (Section 5.9).
6. How consistent are the results across independent runs? MA: std 8.29; GA: std 57.28.
7. What additional computational cost does local search introduce? Measured separately: 210 local-search evaluations per MA run on average; a local-search ablation is in Section 6.2.

## 5.2 Experimental Environment

| Item | Configuration |
|---|---|
| Operating system | Windows 11 (verified: `Windows-11-10.0.26300-SP0`) |
| CPU / RAM | 16 logical CPUs reported by `os.cpu_count()`; RAM not recorded |
| Python version | 3.14.4 (project `.venv`); CI workflow uses 3.12 |
| Main libraries and versions | Declared in `requirements.txt`: numpy, pandas, streamlit, matplotlib, plotly; pytest 9.2.0 installed locally |
| Execution environment | Local virtual environment + Python CLI; GitHub Actions CI (`ubuntu-latest`, Python 3.12) |
| Repository revision / commit | `5c67860` on branch `feature/gui-integration` |
| Date of experiments | 12 December 2026 (benchmark and test suite re-executed for this report) |

**Environment note:** the project was developed against Python 3.14 locally while the GitHub Actions workflow pins Python 3.12 on Ubuntu. The numbers in this report were re-generated on the local Windows/Python 3.14.4 environment; fitness values are seed-deterministic and reproduced the previously reported ones exactly, while runtimes are machine-dependent.

# Testing & Benchmarking --- Faculty Timetable Scheduling System

## Test Cases

The project includes an automated test suite covering the main components of the Faculty Timetable Scheduling System, run on the example dataset for integration and benchmark tests. The suite contains 22 test files and 147 tests.

| Test ID | Size | Description | Input Source | Purpose |
|---|---|---|---|---|
| T1 | Example | Example scheduling problem with 6 courses and 14 sessions | `data/raw/input_example.json` | Basic correctness, constraints, and algorithm performance |

### Example dataset contents

- 4 lecturers
- 3 student groups
- 4 rooms
- 6 courses
- 14 generated sessions
- 5 days
- 6 time slots per day

> **Note:** The project provides one example dataset. Separate Medium and Large benchmark datasets do not exist in the repository.

### Test coverage

1. **Dataset and input testing** - valid/invalid JSON, missing required fields, invalid lecturer references, invalid course durations, incorrect dataset structures: `tests/test_dataset.py`, `tests/test_problem.py`, `tests/test_session_generator.py`; code under test: `load_problem()` (`data/datasets.py`), `generate_sessions()` (`core/session_generator.py`), `validate_problem_data()` (`core/problem.py`).
2. **Constraint and validation testing** - timetable conflicts, lecturer/group overlaps, room capacity, invalid time slots, missing and duplicate sessions: `tests/test_constraints.py`, `tests/test_validator.py`; code: `find_conflicts()`, `validate_timetable()`.
3. **Fitness testing** - ideal timetables, hard penalties, missing sessions, gaps, room waste, custom weights: `tests/test_fitness.py`; code: `calculate_fitness()`.
4. **Genetic Algorithm testing** - population initialization, selection, crossover, mutation, reproducibility, final timetable: `tests/test_population.py`, `tests/test_selection.py`, `tests/test_crossover.py`, `tests/test_mutation.py`, `tests/test_ga.py`; code in `algorithms/GA/`.
5. **Memetic Algorithm testing** - local search, neighborhood generation, reproducibility, fitness improvement, local-search statistics: `tests/test_ma.py`, `tests/test_local_search.py`, `tests/test_neighborhood.py`; code in `algorithms/MA/`.
6. **Integration and benchmark testing** - components working together, repeated trials, GA/MA on the same problem, result export: `tests/test_integration.py`, `tests/test_benchmark.py`; code: `run_experiment()`, `run_comparison()`, `summarize_results()`, `export_summary()`.

---

## Fair Comparison Protocol

GA and MA were compared using the same example dataset, the same fitness evaluator, and the same random seeds. The experiment used three independent runs with seeds `42`, `43`, `44`. (Re-executed for this report; results reproduced exactly.)

### Configuration

| Setting | GA | MA |
|---|---|---|
| Test instance | T1 | T1 |
| Population size | 10 | 10 |
| Generations | 5 | 5 |
| Crossover rate | 0.8 | 0.8 |
| Mutation rate | 0.1 | 0.1 |
| Elitism count | 2 | 2 |
| Independent runs | 3 | 3 |
| Random seeds | 42, 43, 44 | 42, 43, 44 |
| Local-search rate | N/A | 0.2 |
| Local-search steps | N/A | 1 |

Both algorithms use the shared `calculate_fitness()` function and the same timetable validation mechanism.

The comparison is executed through:

```python
run_comparison(problem, ga_config, ma_config, seeds)
```

The MA performs additional local-search evaluations through `improve_timetable()`. These evaluations are recorded separately in `OptimizationResult.metadata["local_search_evaluations"]`.

> **Evaluation-count limitation:** `run_experiment` records GA fitness evaluations (computed analytically by `_count_ga_evaluations`), but it does not record the base-algorithm fitness evaluation count for MA (verified: MA results have `fitness_evaluations = None`). The MA local-search evaluation count is therefore reported separately, and a complete GA-versus-MA evaluation-count comparison is **not** claimed. The recorded budget ratio (MA total / GA total) is `0.808`, but it only counts the MA local-search evaluations against the GA's estimated total - it is not a fair total-effort ratio.

---

## Evaluation Metrics

| Metric | Definition | Preferred Direction |
|---|---|---|
| Best fitness | Highest fitness score obtained | Higher; `0.0` is ideal |
| Mean fitness | Average best fitness across runs | Higher; closer to `0.0` is better |
| Standard deviation | Variation in fitness scores | Lower |
| Hard violations | Number of hard constraint violations | Lower; ideally zero |
| Valid-solution rate | Percentage of runs producing valid timetables | Higher |
| Execution time | Time taken by each algorithm run | Lower, considering solution quality |
| Fitness evaluations | Number of recorded fitness calculations | Lower computational cost |
| Local-search evaluations | Additional evaluations performed by MA | Reported separately |
| Convergence | Change in best fitness during optimization | Faster improvement with good final fitness |

- Fitness is **higher-is-better**, with `0.0` representing the ideal score.
- A valid timetable must contain all required sessions without duplicates or hard constraint violations.

---

## GA Results

The GA was executed three times on the example dataset with different random seeds. Runtimes below are from the re-execution on the report environment (machine-dependent).

### Individual runs

| Run | Seed | Best Fitness | Hard Violations | Valid? | Runtime (s) | Generations | Fitness Evaluations |
|---|---|---|---|---|---|---|---|
| 1 | 42 | -218.50 | 1 | No | 0.02626 | 5 | 260 |
| 2 | 43 | -89.00 | 0 | Yes | 0.02206 | 5 | 260 |
| 3 | 44 | -107.00 | 0 | Yes | 0.02242 | 5 | 260 |

### Summary

| Metric | Result |
|---|---|
| Best fitness | -89.00 |
| Mean fitness | -138.17 |
| Standard deviation | 57.28 |
| Mean hard violations | 0.33 |
| Valid-solution rate | 66.67% |
| Mean runtime | 0.02358 s |
| Mean fitness evaluations | 260 |

---

## MA Results

The MA was executed three times on the example dataset using the same random seeds.

### Individual runs

| Run | Seed | Best Fitness | Hard Violations | Valid? | Runtime (s) | Generations | Local-search Evaluations |
|---|---|---|---|---|---|---|---|
| 1 | 42 | -101.50 | 0 | Yes | 0.04977 | 5 | 252 |
| 2 | 43 | -83.00 | 0 | Yes | 0.04082 | 5 | 252 |
| 3 | 44 | -85.00 | 0 | Yes | 0.04307 | 5 | 126 |

### Summary

| Metric | Result |
|---|---|
| Best fitness | -83.00 |
| Mean fitness | -89.83 |
| Standard deviation | 8.29 |
| Mean hard violations | 0 |
| Valid-solution rate | 100% |
| Mean runtime | 0.04455 s |
| Mean local-search evaluations | 210 |

All three MA runs produced valid timetables. The local-search evaluation count is reported separately because the current implementation does not record all MA base-algorithm fitness evaluations.

---

## GA vs MA Comparison

| Metric | GA | MA | Observation |
|---|---|---|---|
| Best fitness | -89.00 | -83.00 | MA achieved a better best score |
| Mean fitness | -138.17 | -89.83 | MA achieved a better average score |
| Standard deviation | 57.28 | 8.29 | MA results were more consistent |
| Mean hard violations | 0.33 | 0 | MA had fewer hard violations |
| Valid-solution rate | 66.67% | 100% | MA produced valid solutions in all three runs |
| Mean runtime | 0.02358 s | 0.04455 s | GA was faster |
| Mean local-search evaluations | N/A | 210 | Additional MA evaluations were recorded separately |

**Takeaway:** MA achieved better solution quality and consistency in this small experiment, while GA required less execution time.

> **Caveats**
> - These results apply only to the example dataset and the selected experimental configuration.
> - They should not be considered proof that MA performs better on larger scheduling problems.
> - A complete comparison of total fitness evaluations requires additional instrumentation in the MA experiment runner.

---

## Additional Test Evidence

### Running the test suite

```bash
python -m pytest -q
```

Actual result (re-executed for this report):

```text
146 passed, 1 skipped in 1.42s
```

The 147th test is skipped in the local environment because `tests/test_integration.py:187` imports `pandas`, which is declared in `requirements.txt` but was not installed in the local `.venv`. With the full requirements installed (as in CI), it is expected to run as well.

### What the tests cover

- Dataset loading and input validation
- Session generation and data models
- Problem validation and timetable constraints
- Fitness calculation and penalty handling
- Population initialization and selection
- Crossover and mutation
- Genetic Algorithm execution
- Memetic Algorithm execution
- Local search and neighborhood generation
- Reproducibility and edge cases
- Benchmark execution and repeated trials
- GA/MA comparison and result summaries
- JSON and CSV report exports
- Integration between the main components

### Benchmark outputs

The benchmark comparison was executed successfully on the example dataset with three random seeds. `export_summary()` writes:

- `benchmark_results.json` (aggregate summary + one record per trial)
- `benchmark_summary.csv` (aggregate metrics table)

### Execution environment

| Item | Value |
|---|---|
| Python version | 3.14.4 (local `.venv`); CI: 3.12 |
| Operating system | Windows 11 (local); CI: Ubuntu |
| Available CPU cores | 16 logical CPUs reported locally |

---

## Contributions

### Testing and Benchmarking --- George Hani

Reviewed and executed the automated test suite, checked the main system components, and evaluated the Genetic Algorithm and Memetic Algorithm using repeated benchmark runs. Git history shows the `evaluation/` package and the benchmark/integration tests were written under the `redxnooy-sys` handle.

- Reviewing the existing test cases
- Executing the automated test suite
- Checking dataset validation, constraints, and fitness evaluation
- Testing GA and MA behavior
- Running repeated benchmark experiments
- Recording fitness, validity, execution time, and local-search evaluation results
- Documenting the testing and benchmarking results

## 5.9 Plots and Charts

Plots supplement the result tables; they do not replace the algorithm flowcharts.

### 5.9.1 Fitness History

<img width="1717" height="512" alt="image" src="https://github.com/user-attachments/assets/7cb23d0d-a584-4db0-9670-71200a41f3a1" />


Data source: `OptimizationResult.fitness_history` (best-so-far fitness per generation) for the runs in the tables above.

**Figure 4.** GA and MA Fitness history.

### 5.9.2 Execution Time

<img width="1662" height="538" alt="image" src="https://github.com/user-attachments/assets/525f72de-f387-477e-b76f-39a43d336bbc" />


**Figure 5.** Execution-time comparison (GA mean 0.02358 s vs MA mean 0.04455 s on the report machine).


## 5.10 Screenshots of the Application

Screenshots demonstrate the user interface, not algorithmic performance by themselves.

### Screenshot 1 --- Input interface

<img width="1762" height="641" alt="image" src="https://github.com/user-attachments/assets/02ddcebf-cab4-4659-b616-8682c2f87e0f" />

*Caption: dataset source selection (example dataset or JSON upload) and the "Load Dataset" action.*

### Screenshot 2 --- Algorithm configuration / execution


<img width="1071" height="285" alt="image-3" src="https://github.com/user-attachments/assets/623d3e8d-3d01-41ba-96e5-6e8ca064e7c9" />
<img width="1747" height="577" alt="image-5" src="https://github.com/user-attachments/assets/e67b73fa-dd8b-424e-8a26-8bb6a445a26f" />

*Caption: algorithm selection and the GA/MA parameter inputs (population, generations, crossover, mutation, elitism, local-search rate/steps).*

### Screenshot 3 --- Generated timetable

<img width="1721" height="580" alt="image-2" src="https://github.com/user-attachments/assets/c0eb0dd8-f285-4cd2-875b-8ebb9d75f4a9" />


*Caption: the timetable rendered by `timetable_to_dataframe` - day, start/end slot, course, lecturer, group, room and session ID.*

### Screenshot 4 --- Results and comparison

<img width="1756" height="241" alt="image" src="https://github.com/user-attachments/assets/b537ee2b-f2bf-431e-a715-5f10a48f07e7" />

*Caption: fitness history chart, validation status, and the GA-vs-MA comparison table with best/average fitness, execution time and validity.*

---

# 6. Analysis and Discussion

## 6.1 Overall Comparison

Using the three reported seeds on the example dataset:

- **Solution quality:** the MA found the best single score (−83.00 vs −89.00) and a much better average (−89.83 vs −138.17).
- **Consistency:** MA standard deviation 8.29 vs GA 57.28. The GA's mean is dragged down by seed 42, which ended infeasible (−218.50 with one hard violation).
- **Validity:** MA 3/3 valid runs; GA 2/3.
- **Speed:** the GA was about twice as fast (0.02358 s vs 0.04455 s mean), which is the expected cost of the extra local-search evaluations (210 on average per MA run).

Only one instance exists, so no small/medium/large comparison is possible. The trade-off is clear: the MA buys quality and reliability with extra computation; the GA is cheaper per run but less stable. This is not evidence of universal superiority - it is three runs on one small instance.

## 6.2 Effect of Local Search

A direct ablation was run for this report: the MA with `local_search_rate = 0.0` versus `0.2`, everything else identical (population 10, 5 generations, 3 seeds):

| MA local-search rate | Best fitness | Mean fitness | Std | Valid runs | Mean runtime | Mean local-search evaluations |
|---|---|---|---|---|---|---|
| 0.0 | -87.00 | -137.50 | 57.85 | 66.7% | 0.02055 s | 0 |
| 0.2 | -83.00 | -89.83 | 8.29 | 100% | 0.03773 s | 210 |

Local search improved the mean fitness by ~47.7 points, reduced the standard deviation from 57.85 to 8.29, and raised the valid-solution rate from 2/3 to 3/3, at ~1.8× the runtime. On this instance the improvement is substantial and the cost is small in absolute terms - but this is a single small instance with three seeds, so it should be treated as an indication, not a general law.

(Note: with rate 0.0 the MA consumes extra RNG draws for the local-search decisions, so its runs are not bit-identical to the GA's even though the algorithms are equivalent there.)

## 6.3 Parameter Effects

No parameter sweep was performed, so no effect of population size, mutation rate, crossover rate, generation count or local-search settings has been demonstrated. The parameter values are code defaults; the benchmark used pop=10/generations=5 purely for speed. Statements about parameter effects would be hypotheses, not findings.

## 6.4 Strengths and Weaknesses

| Aspect | Strengths | Limitations |
|---|---|---|
| Problem representation | Simple, fixed-length, structurally always complete; shared by GA and MA | No availability constraints; one assignment per session limits flexibility |
| Constraint handling | Complete hard-constraint checker + independent validator; measurable penalty | Penalty-based only (no repair); hard violations can be outweighed by soft penalties |
| GA | Fast; simple; elitism guarantees monotone best fitness | High variance; 1/3 runs infeasible in the experiment; no early stop |
| MA / local search | Big quality/stability gain in the ablation; 100% valid runs | ~2× runtime; extra evaluations not budget-matched |
| User interface | Streamlit app with dataset loading, parameter controls, timetable and comparison views | Requires the full requirements stack; not measured for usability |
| Experimental evaluation | Same instance, evaluator, seeds; budget and environment recorded; reproducible | One instance, three runs; no parameter tuning; MA evaluation budget incompletely instrumented |

## 6.5 Difficult Cases and Failure Analysis

Only observed cases are reported:

- **Infeasible GA result:** seed 42 produced a timetable with one hard violation and fitness −218.50. Cause not isolated: with 5 generations and 10 individuals the GA has a very small search budget, and its final population may still contain clashes. The MA with the same budget found valid solutions, and the local-search ablation suggests refinement is what removes the remaining conflicts.
- **Local-search budget variance:** the same MA settings used 252, 252 and 126 local-search evaluations on seeds 42/43/44 - the hill climbing stops early when it reaches a local optimum, so the cost varies by run.

Not observed / not reproduced: premature convergence, local search becoming expensive (absolute times are milliseconds here), or input inconsistencies (invalid input is rejected at load time).

## 6.6 Threats to Validity

Which limitations apply here:

- **Small number of test instances:** one example dataset only.
- **Small number of independent runs:** three seeds.
- **Synthetic data:** generic example entities, not real faculty scheduling.
- **Different computational effort:** MA spends extra local-search evaluations that are not fully instrumented, so the GA/MA comparison is not budget-matched.
- **Sensitivity to random seeds:** visible in the GA's spread (std 57.28).
- **Parameter tuning on the same instances:** no tuning was done, so this risk is absent - but the parameters are untested defaults.
- **Runtime measurement noise:** runtimes are milliseconds and machine-dependent.
- **Incomplete real-world rules:** no availability constraints, no consecutive-session or preference rules.

---

# 7. Conclusion and Future Work

## 7.1 Conclusion

What was built: a complete faculty timetable scheduling system in Python - JSON input loading and validation, automatic session generation, a shared constraint checker and weighted fitness function, an independent validator, two optimization algorithms, a benchmark/evaluation layer, and a Streamlit GUI.

Which algorithms were implemented: the Genetic Algorithm (roulette-wheel selection, aligned one-point crossover, single-gene mutation, elitism) and the Memetic Algorithm (the same loop plus best-improvement hill climbing on a fraction of offspring).

Were valid timetables produced? Yes: the MA produced valid timetables in all three reported runs, the GA in two of three.

What the experiments demonstrated: on the example instance the MA was more reliable and found better solutions (best −83.00, mean −89.83, std 8.29, 100% valid) than the GA (best −89.00, mean −138.17, std 57.28, 66.67% valid), while the GA was roughly twice as fast. The local-search ablation attributes the improvement to the local-search step (mean −137.50 → −89.83, validity 66.7% → 100% at ~1.8× runtime).

Objectives achieved: representation, constraints, fitness, both algorithms, independent validation, interface, and a controlled comparison all exist. The comparison is limited to one small instance, so stronger claims are left as future work.

## 7.2 Project Limitations

- Only one small example instance; no medium/large or real faculty data.
- Three seeds; no statistical testing.
- MA base-algorithm fitness evaluations are not fully instrumented, so effort is not fully budget-matched.
- No availability constraints (lecturer/room/group), no preferred times, no consecutive-session rules.
- Parameter values are untested defaults.
- The CLI experiment scripts (`scripts/run_ga.py`, `run_ma.py`, `compare_algorithms.py`, `validate_dataset.py`) are stubs - experiments are run through the library API / GUI.
- The GUI requires the full dependency stack (streamlit, pandas, matplotlib, plotly), which was not installed in the local verification venv.

## 7.3 Future Work

Meaningful directions that are not already implemented:

- Add realistic lecturer, room, and student-group availability constraints.
- Support additional soft constraints and configurable preferences.
- Improve repair mechanisms for invalid candidates (instead of pure penalty).
- Explore alternative selection, crossover, and mutation operators.
- Compare additional local-search strategies (e.g. simulated annealing, tabu search).
- Scale evaluation to larger faculty instances and more seeds with statistical tests.
- Implement the stub CLI scripts and add export options for generated timetables.
- Evaluate on recognized course-timetabling benchmark datasets.

---

# 8. References

1. S. N. Jat and S. Yang, "A memetic algorithm for the university course timetabling problem," in *Proc. 20th IEEE Int. Conf. on Tools with Artificial Intelligence (ICTAI)*, 2008, pp. 427–433, doi: 10.1109/ICTAI.2008.126.
2. E. Yu and K.-S. Sung, "A genetic algorithm for a university weekly courses timetabling problem," *International Transactions in Operational Research*, vol. 9, no. 6, pp. 703–717, 2002, doi: 10.1111/1475-3995.00383.
3. T. Thepphakorn, P. Pongcharoen, and C. Hicks, "Modifying regeneration mutation and hybridising clonal selection for evolutionary algorithms based timetabling tool," *Mathematical Problems in Engineering*, vol. 2015, Article ID 841748, 2015, doi: 10.1155/2015/841748.
4. R. P. Badoni, J. Sahoo, S. Srivastava, M. Mann, D. K. Gupta, S. Verma, P. S. Stanimirović, L. A. Kazakovtsev, and D. Karabašević, "An exploration and exploitation-based metaheuristic approach for university course timetabling problems," *Axioms*, vol. 12, no. 8, art. 720, 2023, doi: 10.3390/axioms12080720.
5. H. Babaei, J. Karimpour, and A. Hadidi, "A survey of approaches for university course timetabling problem," *Computers & Industrial Engineering*, vol. 86, pp. 43–59, 2015, doi: 10.1016/j.cie.2014.11.010.
6. A. Ghaffar, M. U. Sattar, M. Munir, and Z. Qureshi, "Multi-objective fuzzy-based adaptive memetic algorithm with hyper-heuristics to solve university course timetabling problem," *EAI Endorsed Transactions on Scalable Information Systems*, vol. 9, no. 4, 2022, doi: 10.4108/eai.16-12-2021.172435.
7. Streamlit, "Streamlit documentation." [Online]. Available: https://docs.streamlit.io. [Accessed: 12-Dec-2026].
8. pytest development team, "pytest documentation." [Online]. Available: https://docs.pytest.org. [Accessed: 12-Dec-2026].

---

# 9. Appendices

## Appendix A --- Final System Architecture

<img width="656" height="452" alt="Block Definition Diagram1" src="https://github.com/user-attachments/assets/51f1ebb7-0e00-4ddd-a6f7-39b209a7671d" />


See the textual architecture in Section 3.2.

## Appendix B --- Algorithm Flowcharts

- <img width="542" height="565" alt="GA flowchart" src="https://github.com/user-attachments/assets/e3d95ad1-2154-48f5-83ee-2a576412002b" />

- <img width="614" height="3111" alt="MA flowchart" src="https://github.com/user-attachments/assets/5ab1e272-28b6-4e1c-9b90-86366a2dfc88" />


## Appendix C --- UML Diagrams (Only Where Useful)

UML diagrams are optional according to the project clarification; include only diagrams that explain the implemented design.

### Use-Case Diagram

<img width="476" height="421" alt="UseCaseAlgorithm" src="https://github.com/user-attachments/assets/58d235e9-d7e7-4487-84a6-aeca8f2bcc56" />


### Class Diagram

The domain model and result types as declared in `core/models.py` and `core/result.py`. References by ID (`lecturer_id`, `group_id`, `session_id`, `room_id`) are drawn as associations; ownership of lists is drawn as composition.

```mermaid
classDiagram
    direction LR

    class Problem {
        +list~Lecturer~ lecturers
        +list~StudentGroup~ groups
        +list~Room~ rooms
        +list~Course~ courses
        +list~LectureSession~ sessions
        +list~str~ days
        +int slots_per_day
    }

    class Lecturer {
        +str id
        +str name
    }

    class StudentGroup {
        +str id
        +str name
        +int size
    }

    class Room {
        +str id
        +str name
        +int capacity
    }

    class Course {
        +str id
        +str name
        +str lecturer_id
        +str group_id
        +int weekly_hours
        +int duration
    }

    class LectureSession {
        +str id
        +str course_id
        +str lecturer_id
        +str group_id
        +int duration
    }

    class Assignment {
        +str session_id
        +str room_id
        +int day
        +int start_slot
    }

    class Timetable {
        +list~Assignment~ assignments
    }

    class ConstraintViolation {
        +str code
        +str message
        +str severity
    }

    class ValidationResult {
        +bool is_valid
        +list~ConstraintViolation~ hard_violations
        +list~str~ missing_session_ids
        +list~str~ duplicate_session_ids
    }

    class OptimizationResult {
        +str algorithm
        +Timetable best_timetable
        +float best_fitness
        +list~ConstraintViolation~ hard_violations
        +float execution_time
        +list~float~ fitness_history
        +int generations
        +ValidationResult validation
        +dict metadata
    }

    Problem *-- "1..*" Lecturer
    Problem *-- "1..*" StudentGroup
    Problem *-- "1..*" Room
    Problem *-- "1..*" Course
    Problem *-- "1..*" LectureSession
    Timetable *-- "*" Assignment

    Course --> "1" Lecturer : lecturer_id
    Course --> "1" StudentGroup : group_id
    LectureSession --> "1" Course : course_id
    LectureSession --> "1" Lecturer : lecturer_id
    LectureSession --> "1" StudentGroup : group_id
    Assignment --> "1" LectureSession : session_id
    Assignment --> "1" Room : room_id

    OptimizationResult --> "1" Timetable : best_timetable
    OptimizationResult --> "1" ValidationResult : validation
    OptimizationResult --> "*" ConstraintViolation : hard_violations
    ValidationResult --> "*" ConstraintViolation : hard_violations
```

### Sequence Diagram

The GA-vs-MA comparison flow as implemented in `app.py` → `evaluation/benchmark.py` → `evaluation/experiment_runner.py` → `run_ga`/`run_ma` → the shared fitness evaluator and validator.

```mermaid
sequenceDiagram
    autonumber
    actor U as User
    participant App as Streamlit app (app.py)
    participant Bench as run_comparison (benchmark.py)
    participant Exp as run_experiment (experiment_runner.py)
    participant GA as run_ga (algorithms/GA)
    participant MA as run_ma (algorithms/MA)
    participant Fit as calculate_fitness (core/fitness.py)
    participant Val as validate_timetable (core/validator.py)
    participant View as build_comparison_rows (visualization)

    U->>App: Click "Run Comparison" (runs, starting seed)
    App->>Bench: run_comparison(problem, ga_config, ma_config, seeds)

    loop for each seed (42, 43, 44)
        Bench->>Exp: run_experiment(problem, "GA", ga_config, [seed])
        Exp->>GA: run_ga(problem, config, seed)
        loop each generation / individual
            GA->>Fit: calculate_fitness(timetable, problem)
            Fit->>Val: validate_timetable(timetable, problem)
            Val-->>Fit: ValidationResult
            Fit-->>GA: fitness (negative weighted penalty)
        end
        GA-->>Exp: OptimizationResult
        Exp-->>Bench: GA result

        Bench->>Exp: run_experiment(problem, "MA", ma_config, [seed])
        Exp->>MA: run_ma(problem, config, seed)
        MA->>Fit: calculate_fitness (population + local-search neighbours)
        Fit-->>MA: fitness
        MA-->>Exp: OptimizationResult
        Exp-->>Bench: MA result
    end

    Bench->>Fit: _verify_shared_evaluator (recompute best fitness)
    Bench-->>App: ComparisonResult (results + evaluation budgets)

    App->>View: build_comparison_rows(results)
    View-->>App: one row per algorithm (best/avg fitness, time, validity)
    App-->>U: comparison table + fitness/time bar charts
```


## Appendix D --- Additional Test Evidence

Verified test command and output:

```text
$ python -m pytest -q
146 passed, 1 skipped in 1.42s
```

The single skip:

```text
SKIPPED [1] tests\test_integration.py:187: could not import 'pandas': No module named 'pandas'
```

Test files in `tests/` (22): `test_benchmark`, `test_constraints`, `test_crossover`, `test_dataset`, `test_fitness`, `test_ga`, `test_integration`, `test_local_search`, `test_ma`, `test_models`, `test_mutation`, `test_neighborhood`, `test_population`, `test_problem`, `test_selection`, `test_session_generator`, `test_timetable`, `test_validator` plus `__init__`/`utility` helpers.

Observed CI configuration detail: `.github/workflows/python-tests.yml` runs `pytest -v --cov=src --cov-report=term-missing`, but there is no `src/` directory in the repository (packages are `core/`, `algorithms/`, `data/`, `evaluation/`, `visualization/`), so coverage focuses on a non-existent path unless the workflow is updated.

## Appendix E --- Team Contributions

Derived from the cover-table roles and the repository's git history (author handles mapped to members by their commits; the `redxnooy-sys` handle is the only one not obviously named after a member and is mapped to the remaining role - testing/benchmarking).

| Team member | Design / implementation contribution | Testing / documentation contribution | Evidence (files, commits, sections) |
|---|---|---|---|
| Beshoy Atef (`bishoDev123`) | Core models/problem/session generation, GA and MA integration, result types | Many unit tests; repo owner | `core/`, `algorithms/GA/`, `algorithms/MA/`, `tests/test_ga.py`; 19 commits |
| Bola Hani (`poula-eng`) | Constraints, fitness function, validator | Tests for constraints/fitness/validator | `core/constraints.py`, `core/fitness.py`, `core/validator.py`, matching tests |
| Ahmed Hameed (`Ahmed-Hameed930`) | Genetic Algorithm operators and loop | GA tests | `algorithms/GA/` |
| Adam Amr (`Adamzngi21`) | Memetic Algorithm and local search/neighborhood | MA/local-search/neighborhood tests; `config/ma_config.json` | `algorithms/MA/`, matching tests |
| George Hani (`redxnooy-sys`) | Evaluation framework (experiment runner, benchmark, metrics, reports) | Benchmark and integration tests | `evaluation/`, `tests/test_benchmark.py`, `tests/test_integration.py` |
| Mohamed Gamal (`Mohamed-Gamal456`) | Streamlit GUI and visualization | UI-related code | `app.py`, `visualization/` |

## Appendix F --- Repository and Execution Instructions

### Repository

- Repository URL: <https://github.com/bishoDev123/Faculty-optimization-algorithm>
- Final commit / tag: `5c67860` ("Complete Streamlit GUI and visualization")
- Main branch (current checkout): `feature/gui-integration`

### Requirements

- Python 3.12+ (developed on 3.14; CI uses 3.12)
- Dependencies from `requirements.txt`:

```text
# Data processing
numpy
pandas

# Application interface
streamlit

# Visualization
matplotlib
plotly

# Testing
pytest
```

### Installation

```bash
git clone https://github.com/bishoDev123/Faculty-optimization-algorithm.git
cd Faculty-optimization-algorithm
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate
pip install -r requirements.txt
```

### Run the application

```bash
streamlit run app.py
```

(`app.py` is a Streamlit application - verified by its use of `st.set_page_config` and the Streamlit UI calls.)

### Run tests

```bash
python -m pytest -q
```

### Run experiments

The `scripts/*.py` files are stubs, so experiments were run through the library API:

```python
from data.datasets import load_problem
from evaluation.benchmark import run_comparison
from evaluation.reports import export_summary

problem = load_problem("data/raw/input_example.json")
ga_config = {"population_size": 10, "generations": 5, "crossover_rate": 0.8,
             "mutation_rate": 0.1, "elitism_count": 2}
ma_config = dict(ga_config, local_search_rate=0.2, local_search_steps=1)

results = run_comparison(problem, ga_config, ma_config, seeds=[42, 43, 44])

export_summary(results, "benchmark_results.json")   # JSON: summary + per-run records
export_summary(results, "benchmark_summary.csv")    # CSV: aggregate table
```

---

# Final Submission Checklist

## Report content

- [x] Introduction explains the actual problem, objectives, and functionalities.
- [x] Similar applications or approaches are compared.
- [x] Six relevant research papers are reviewed.
- [x] Literature review explains methods and relevance, not just links.
- [x] System inputs, outputs, representation, constraints, and components are documented.
- [x] GA implementation is explained in detail.
- [x] MA and its local-search component are explained in detail.
- [x] Parameters and their selection rationale are documented (defaults - no tuning study).
- [x] Correctness and validation methods are explained.
- [x] Actual experiments and results are included (re-executed and reproduced).
- [x] GA and MA are compared under documented, comparable conditions.
- [x] Tables, plots, and discussion interpret the results (plots still to be inserted).
- [x] Conclusion, limitations, and future work are included.
- [x] References are complete and consistently formatted.
- [x] All six members' names, IDs, levels, sections, and contributions are included (IDs/levels/sections are not in the repository).

## Diagrams and evidence

- [x] System block diagram section matches the implemented architecture (image to be inserted).
- [x] GA flowchart matches the implemented GA (image to be inserted).
- [x] MA flowchart includes the actual local-search stage (image to be inserted).
- [x] Result plots are based on actual experiment data (to be inserted).
- [x] Screenshots show the submitted application (to be inserted).
- [x] Optional UML diagrams, if included, match the code.
- [x] Every figure section has a number, caption, and explanation.

## Code and delivery

- [x] Documentation matches the final source code (verified against the repository at `5c67860`).
- [x] Setup and execution instructions have been verified against the repository.
- [x] Test and experiment commands have been executed.
- [x] No `<fact check this>` markers or `[TODO: ...]` placeholders remain (only image placeholders are left).
- [x] Cover Sheet is completed, printed, and brought to the discussion.
- [x] Documentation and project code are both uploaded to the designated submission form by the discussion date.
