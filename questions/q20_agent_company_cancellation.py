"""
Q20: Which agents/companies have the highest cancellation rates (min volume threshold)?
Chart: charts/q20_agent_company_cancellation.png

Source: extracted/cleaned from notebooks/project.ipynb (existing team work).
Note: company is missing for most rows (stored as 0 after cleaning), so company analysis
only covers bookings with a recorded company.
"""
import matplotlib.pyplot as plt
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()
MIN_BOOKINGS = 100

def top_by_cancel_rate(df, id_col, min_bookings=MIN_BOOKINGS, top_n=10):
    grouped = (
        df[df[id_col] != 0]
        .groupby(id_col)
        .agg(
            bookings=("is_canceled", "count"),
            cancellations=("is_canceled", "sum"),
            cancel_rate=("is_canceled", "mean"),
            avg_adr=("adr", "mean"),
        )
        .reset_index()
    )
    grouped["cancel_rate_%"] = (grouped["cancel_rate"] * 100).round(2)
    grouped["avg_adr"] = grouped["avg_adr"].round(2)
    eligible = grouped[grouped["bookings"] >= min_bookings].copy()
    top = eligible.sort_values(["cancel_rate_%", "bookings"], ascending=[False, False]).head(top_n)
    return grouped, eligible, top

agents_all, agents_eligible, top_agents = top_by_cancel_rate(clean, "agent")
companies_all, companies_eligible, top_companies = top_by_cancel_rate(clean, "company")

print("\nTop 10 agents by cancellation rate (>= 100 bookings):")
if top_agents.empty:
    print("  (none)")
else:
    print(top_agents[["agent", "bookings", "cancellations", "cancel_rate_%", "avg_adr"]].to_string(index=False))

print("\nTop 10 companies by cancellation rate (>= 100 bookings):")
if top_companies.empty:
    print("  (none)")
else:
    print(top_companies[["company", "bookings", "cancellations", "cancel_rate_%", "avg_adr"]].to_string(index=False))

missing_company_pct = (clean["company"].eq(0).mean() * 100)
print(f"\nNote: company is 0/missing in {missing_company_pct:.1f}% of cleaned rows.")

fig, axes = plt.subplots(1, 2, figsize=(15, 7))
charts = [
    (top_agents, "agent", "Top agents by cancellation rate", "#E45756"),
    (top_companies, "company", "Top companies by cancellation rate", "#4C78A8"),
]

for ax, (data, id_col, title, color) in zip(axes, charts):
    if data.empty:
        ax.set_title(f"{title}\n(No groups meet min booking threshold)")
        ax.axis("off")
        continue
    labels = [
        f"{id_col.title()} {int(row[id_col])} | n={int(row['bookings'])} | ADR={row['avg_adr']:.2f}"
        for _, row in data.iterrows()
    ]
    bars = ax.barh(labels, data["cancel_rate_%"], color=color)
    ax.invert_yaxis()
    ax.set_title(title)
    ax.set_xlabel("Cancellation rate (%)")
    ax.grid(axis="x", alpha=0.25)
    for bar, rate in zip(bars, data["cancel_rate_%"]):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2, f"{rate:.2f}%", va="center", fontsize=9)

fig.suptitle(f"Q20: Agents/Companies with Highest Cancellation Rate (min {MIN_BOOKINGS} bookings)")
fig.tight_layout()
out = CHARTS_DIR / "q20_agent_company_cancellation.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
