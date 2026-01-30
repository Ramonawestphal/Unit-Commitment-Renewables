from src.utils.data_loader import load_input_data, extract_parameters
from src.model.formulations.uc_formulation_2_startup_shutdown import solve_uc_formulation_2
import pandas as pd


def run_experiments(alphas, lambda_s=10):
    demand_data, generators_data = load_input_data()
    params = extract_parameters(demand_data, generators_data)

    system_results = []
    generator_results = []

    for scenario in range(1, 6):
        p_RE = {t + 1: demand_data.iloc[t, scenario + 1] for t in range(params["T"])}

        for alpha in alphas:
            model = solve_uc_formulation_2(
                params,
                lambda_s=lambda_s,
                alpha=alpha,
                p_RE=p_RE
            )

            if model.Status != 2:
                continue

            # -------------------------
            # System-level results
            # -------------------------
            system_results.append({
                "Scenario": scenario,
                "Alpha": alpha,
                "TotalCost": model.ObjVal
            })

            # -------------------------
            # Generator-level results
            # -------------------------
            for i in range(1, params["I"] + 1):
                usage = sum(
                    model.getVarByName(f"u[{t},{i}]").X
                    for t in range(1, params["T"] + 1)
                )

                generator_results.append({
                    "Scenario": scenario,
                    "Alpha": alpha,
                    "Generator": i,
                    "Usage": usage
                })

    return (
        pd.DataFrame(system_results),
        pd.DataFrame(generator_results)
    )


if __name__ == "__main__":
    system_df, generator_df = run_experiments(alphas=[0, 0.3, 0.7, 1.0])

    system_df.to_csv("results/tables/system_costs.csv", index=False)
    generator_df.to_csv("results/tables/generator_usage.csv", index=False)
