
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("results/tables/generator_usage.csv")

generator_map = {
    1: "Nuclear", 2: "Coal (Type 1)", 3: "Coal (Type 2)", 4: "Biomass",
    5: "Gas (CCGT) 1", 6: "Gas (CCGT) 2",
    7: "Flexible Gas Turbine (CHP) 1", 8: "Flexible Gas Turbine (CHP) 2"
}
df["Generator Type"] = df["Generator"].map(generator_map)

agg = (
    df.groupby(["Alpha", "Generator Type"])["Usage"]
      .mean()
      .reset_index()
)

plt.figure(figsize=(10, 6))
sns.lineplot(
    data=agg,
    x="Alpha",
    y="Usage",
    hue="Generator Type",
    marker="o"
)

plt.xlabel("Renewable penetration (α)")
plt.ylabel("Average usage (periods on)")
plt.title("Generator Displacement under Increasing Renewable Penetration")
plt.grid(True)
plt.tight_layout()
plt.savefig("results/figures/generator_displacement.png", dpi=300)
plt.close()
