import pandas as pd

df = pd.read_csv("results/tables/generator_usage.csv")

# Average usage per generator & alpha
avg_usage = (
    df.groupby(["Generator", "Alpha"])["Usage"]
      .mean()
      .reset_index()
)

usage_0 = avg_usage[avg_usage["Alpha"] == 0]
usage_1 = avg_usage[avg_usage["Alpha"] == 1]

merged = usage_0.merge(
    usage_1,
    on="Generator",
    suffixes=("_noRE", "_RE")
)

merged["UsageDrop"] = merged["Usage_noRE"] - merged["Usage_RE"]
merged.sort_values("UsageDrop", ascending=False, inplace=True)

print(merged)
