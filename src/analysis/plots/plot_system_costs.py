# src/analysis/plots/plot_system_costs.py

import pandas as pd
import matplotlib.pyplot as plt

# Load system-level cost results
df = pd.read_csv("results/tables/system_costs.csv")

# Average over renewable scenarios
avg_costs = (
    df.groupby("Alpha")["TotalCost"]
      .mean()
      .reset_index()
)

plt.figure(figsize=(8, 5))
plt.plot(
    avg_costs["Alpha"],
    avg_costs["TotalCost"],
    marker="o",
    linewidth=2
)

plt.xlabel("Renewable penetration (α)")
plt.ylabel("Total system cost")
plt.title("System Cost vs Renewable Penetration")
plt.grid(True)
plt.tight_layout()

plt.savefig("results/figures/system_cost_vs_alpha.png", dpi=300)
plt.close()
