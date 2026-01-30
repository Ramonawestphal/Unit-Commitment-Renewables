# src/analysis/plots/plot_robust_costs.py

import pandas as pd
import matplotlib.pyplot as plt

# Load robust experiment results
df = pd.read_csv("results/tables/robust_system_costs.csv")

# Plot cost vs gamma for each alpha
plt.figure(figsize=(8, 5))

for alpha in sorted(df["Alpha"].unique()):
    subset = df[df["Alpha"] == alpha]
    plt.plot(
        subset["Gamma"],
        subset["TotalCost"],
        marker="o",
        linewidth=2,
        label=f"α = {alpha}"
    )

plt.xlabel("Conservatism parameter (γ)")
plt.ylabel("Total system cost")
plt.title("Cost of Robustness under Renewable Uncertainty")
plt.legend(title="Renewable penetration")
plt.grid(True)
plt.tight_layout()

plt.savefig("results/figures/robust_cost_vs_gamma.png", dpi=300)
plt.close()
