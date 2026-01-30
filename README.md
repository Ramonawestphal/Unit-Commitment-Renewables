# Unit Commitment under Renewable Integration and Uncertainty

This repository implements and analyzes multiple **Mixed-Integer Linear Programming (MILP)** formulations of the **Unit Commitment Problem (UCP)** in electricity generation.  
The project focuses on computational efficiency, renewable energy integration, and uncertainty modeling.

The codebase was developed in the context of a graduate-level seminar and has been refactored into a modular, reproducible research pipeline.

---

## Project Overview

The Unit Commitment Problem determines cost-minimizing on/off schedules and dispatch levels for power generators while satisfying operational constraints such as capacity limits, minimum up- and downtime, and demand balance.

This project provides:
- Two deterministic MILP formulations of the UCP
- An extension incorporating renewable energy penetration
- A robust optimization formulation to handle renewable uncertainty
- A clean experiment–analysis pipeline for reproducible results

---

## Model Formulations

### Deterministic Formulation 1 (Logical Constraints)
- Uses a single on/off variable and a startup indicator
- Minimum up- and downtime enforced via logical constraints linking future periods
- Intuitive but computationally less efficient due to a weaker LP relaxation

**File:**  
`src/model/formulations/uc_formulation_1_logical.py`

---

### Deterministic Formulation 2 (Startup/Shutdown Variables)
- Explicit startup and shutdown binary variables
- Minimum up- and downtime enforced using rolling-sum constraints
- Achieves the same optimal cost as Formulation 1 with significantly reduced solve time

**File:**  
`src/model/formulations/uc_formulation_2_startup_shutdown.py`

---

### Robust Unit Commitment
- Models renewable generation uncertainty using a worst-case approach
- Renewable output is assumed to be at least  
  \[
  \gamma \cdot \alpha \cdot \hat r_t
  \]
- Captures the trade-off between cost efficiency and robustness

**File:**  
`src/model/robust/uc_robust_formulation.py`

---

## Renewable Energy Integration

Renewable energy is incorporated directly into the demand balance constraint.  
Multiple renewable scenarios are provided in the demand data, allowing for systematic analysis of increasing renewable penetration levels.

Key questions addressed:
- Which conventional generators are displaced first?
- How does renewable penetration affect total system cost?
- What role does generator flexibility play?

---

## Experiment Pipeline

The project follows a strict separation between modeling, experiments, and analysis:


### Deterministic Experiments
Runs renewable penetration scenarios using Formulation 2.

python src/experiments/run_renewable_experiments.py

Outputs:

results/tables/system_costs.csv

results/tables/generator_usage.csv

### Robust Experiments

python src/experiments/run_robust_experiments.py

Output:

results/tables/robust_system_costs.csv

### Analysis
All analysis is performed outside the optimization models, using pandas and plotting libraries.

Examples include:

Generator displacement under increasing renewable penetration

Cost impact of removing individual generators

Comparison between deterministic and robust system costs

Analysis scripts are located in:
src/analysis/

## Results Overview

### Generator Displacement
Flexible gas turbines are displaced first as renewable penetration increases,
while baseload units such as nuclear remain largely unaffected.

![Generator displacement](results/figures/generator_displacement.png)

Additional figures are available in `results/figures/`.


### Requirements
Install dependencies via:

pip install -r requirements.txt

Solver requirement:
This project uses Gurobi.
A free academic license is sufficient for running all models.

### Project Context

This project was developed as part of a undergraduate-level seminar in energy systems optimization.
The work was conducted in a team of four; this repository focuses on the modeling, implementation, and computational analysis components.

### Key Takeaways

Model formulation has a significant impact on computational performance

Flexible generators are displaced first as renewable penetration increases

Robust optimization increases system cost but provides protection against adverse renewable outcomes

Nuclear and baseload units remain economically competitive under high renewable penetration