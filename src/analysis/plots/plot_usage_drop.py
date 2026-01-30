import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("results/tables/generator_usage.csv")

generator_map = {
    1: "Nuclear", 2: "Coal (Type 1)", 3: "Coal (Type 2)", 4: "Biomass",
    5: "Gas (CCGT) 1", 6: "Gas (CCGT) 2",
    7: "Flexible Gas Turbine (CHP) 1", 8: "Flexible Gas Turbine (CHP) 2"
}
df["Generator Type"] = df["Generator"].map(generator_map)

avg = df.groupby(["Alpha", "Generator Type"])["Usage"].mean().reset_index()

usage_0 = avg[avg["Alpha"] == 0]
usage_1 = avg[avg["Alpha"] == 1]

merged = usage_0.merge(
    usage_1,
    on="Generator Type",
    suffixes=("_alpha0", "_alpha1")
)

merged["Usage Drop"] = merged["Usage_alpha0"] - merged["Usage_alpha1"]
merged.sort_values("Usage Drop", ascending=False, inplace=True)

plt.figure(figsize=(10, 6))
plt.barh(merged["Generator Type"], merged["Usage Drop"])
plt.xlabel("Reduction in usage")
plt.title("Generator Usage Reduction from α = 0 to α = 1")
plt.tight_layout()
plt.savefig("results/figures/usage_drop.png", dpi=300)
plt.close()
