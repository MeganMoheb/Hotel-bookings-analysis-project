"""
Q7: How does total realized revenue change by month and by year?
Chart: charts/q07_revenue_month_year.png
"""
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from data_prep import load_clean, CHARTS_DIR, MONTHS

clean = load_clean()

monthly_revenue = (
    clean.groupby("arrival_month_num")["realized_revenue"].sum().reindex(range(1, 13), fill_value=0)
)
monthly_revenue.index = [MONTHS[n - 1] for n in monthly_revenue.index]

yearly_revenue = clean.groupby("arrival_date_year")["realized_revenue"].sum().sort_index()

print("Monthly realized revenue:")
for m, v in monthly_revenue.items():
    print(f"  {m}: {v:,.2f}")
print("\nYearly realized revenue:")
for y, v in yearly_revenue.items():
    print(f"  {y}: {v:,.2f}")

fig, axes = plt.subplots(1, 2, figsize=(16, 7))
fig.patch.set_facecolor("#F5F7FB")

# Monthly
ax = axes[0]
bars = ax.bar(monthly_revenue.index, monthly_revenue.values, color="#5B8FF9", edgecolor="white", linewidth=1)
bars[monthly_revenue.values.argmax()].set_color("#F6BD16")
ax.set_title("Total Realized Revenue by Month", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Month")
ax.set_ylabel("Realized Revenue (Millions)")
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x / 1_000_000:.1f}"))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", linestyle="--", alpha=0.25)
ax.set_axisbelow(True)
ax.bar_label(bars, labels=[f"{v / 1_000_000:.1f}M" for v in monthly_revenue.values], padding=3, fontsize=8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# Yearly
ax = axes[1]
bars = ax.bar(yearly_revenue.index.astype(str), yearly_revenue.values, color="#61DDAA", edgecolor="white", linewidth=1)
bars[list(yearly_revenue.values).index(max(yearly_revenue.values))].set_color("#F6BD16")
ax.set_title("Total Realized Revenue by Year", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Year")
ax.set_ylabel("Realized Revenue (Millions)")
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x / 1_000_000:.1f}"))
ax.grid(axis="y", linestyle="--", alpha=0.25)
ax.set_axisbelow(True)
ax.bar_label(bars, labels=[f"{v / 1_000_000:.1f}M" for v in yearly_revenue.values], padding=3, fontsize=9)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.suptitle("Q7: Revenue Analysis by Month and Year", fontsize=17, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.94])
out = CHARTS_DIR / "q07_revenue_month_year.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
