from src.utils.data_loader import load_input_data, extract_parameters
from src.model.robust.uc_robust_formulation import solve_uc_robust
import pandas as pd


def run_robust_experiments(
    alphas,
    gammas,
    lambda_s=10
):
    """
    Runs robust UC experiments for different renewable penetration
    levels (alpha) and conservatism parameters (gamma).

    Returns
    -------
    pd.DataFrame with system-level costs.
    """

    demand_data, generators_data = load_input_data()
    params = extract_parameters(demand_data, generators_data)

    # Renewable forecast (assumed column 2 in demand file)
    r_hat = {t + 1: demand_data.iloc[t, 2] for t in range(params["T"])}

    results = []

    for alpha in alphas:
        for gamma in gammas:

            model = solve_uc_robust(
                params=params,
                r_hat=r_hat,
                alpha=alpha,
                gamma=gamma,
                lambda_s=lambda_s
            )

            if model.Status == 2:  # optimal
                results.append({
                    "Alpha": alpha,
                    "Gamma": gamma,
                    "TotalCost": model.ObjVal
                })
            else:
                results.append({
                    "Alpha": alpha,
                    "Gamma": gamma,
                    "TotalCost": None
                })

    return pd.DataFrame(results)


if __name__ == "__main__":
    df = run_robust_experiments(
        alphas=[0.3, 0.7, 1.0],
        gammas=[0.6, 0.8, 1.0]
    )

    df.to_csv("results/tables/robust_system_costs.csv", index=False)
