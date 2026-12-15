"""
Q10: Which market segment generates the highest realized revenue and which has the highest ADR?
Chart: charts/q10_revenue_adr_by_market_segment.png
"""
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

revenue_by_segment = (
    clean.groupby("market_segment")["realized_revenue"].sum().sort_values(ascending=False)
)
adr_by_segment = (
    clean.groupby("market_segment")["adr"].mean().sort_values(ascending=False)
)

print("Total realized revenue by market segment:")
for k, v in revenue_by_segment.items():
    print(f"  {k}: {v:,.2f}")
print("\nAverage ADR by market segment:")
for k, v in adr_by_segment.items():
    print(f"  {k}: {v:.2f}")

print(f"\nHighest revenue segment: {revenue_by_segment.idxmax()}")
print(f"Highest ADR segment: {adr_by_segment.idxmax()}")

fig, axes = plt.subplots(1, 2, figsize=(16, 7))
fig.patch.set_facecolor("#F5F7FB")

# Revenue
ax = axes[0]
colors = ["#F6BD16" if i == 0 else "#5B8FF9" for i in range(len(revenue_by_segment))]
bars = ax.bar(revenue_by_segment.index.astype(str), revenue_by_segment.values, color=colors, edgecolor="white", linewidth=1)
ax.set_title("Total Realized Revenue by Market Segment", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Market Segment")
ax.set_ylabel("Realized Revenue (Millions)")
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x / 1_000_000:.1f}"))
ax.tick_params(axis="x", rotation=35)
ax.bar_label(bars, labels=[f"{v / 1_000_000:.1f}M" for v in revenue_by_segment.values], padding=3, fontsize=8)
ax.grid(axis="y", linestyle="--", alpha=0.25)
ax.set_axisbelow(True)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# ADR
ax = axes[1]
colors = ["#F6BD16" if i == 0 else "#61DDAA" for i in range(len(adr_by_segment))]
bars = ax.bar(adr_by_segment.index.astype(str), adr_by_segment.values, color=colors, edgecolor="white", linewidth=1)
ax.set_title("Average ADR by Market Segment", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Market Segment")
ax.set_ylabel("Average ADR")
ax.tick_params(axis="x", rotation=35)
ax.bar_label(bars, labels=[f"{v:,.2f}" for v in adr_by_segment.values], padding=3, fontsize=8)
ax.grid(axis="y", linestyle="--", alpha=0.25)
ax.set_axisbelow(True)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.suptitle("Q10: Revenue and ADR by Market Segment", fontsize=17, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.94])
out = CHARTS_DIR / "q10_revenue_adr_by_market_segment.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
