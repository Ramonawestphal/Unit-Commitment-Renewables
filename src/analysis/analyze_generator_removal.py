from src.utils.data_loader import load_input_data, extract_parameters
from src.model.formulations.uc_formulation_2_startup_shutdown import solve_uc_formulation_2
import pandas as pd


def analyze_generator_removal(lambda_s=10):
    demand_data, generators_data = load_input_data()

    baseline_params = extract_parameters(demand_data, generators_data)
    baseline_model = solve_uc_formulation_2(baseline_params, lambda_s=lambda_s)

    if baseline_model.Status != 2:
        raise RuntimeError("Baseline model infeasible.")

    baseline_cost = baseline_model.ObjVal

    results = []

    for i in range(len(generators_data)):
        # Remove generator i
        reduced_generators = generators_data.drop(i).reset_index(drop=True)
        params = extract_parameters(demand_data, reduced_generators)

        model = solve_uc_formulation_2(params, lambda_s=lambda_s)

        if model.Status == 2:
            pct_increase = (
                (model.ObjVal - baseline_cost) / baseline_cost * 100
            )
        else:
            pct_increase = None  # infeasible

        results.append({
            "RemovedGenerator": i + 1,
            "PctCostIncrease": pct_increase
        })

    return pd.DataFrame(results)


if __name__ == "__main__":
    df = analyze_generator_removal()
    df.to_csv("results/tables/generator_removal_impact.csv", index=False)
