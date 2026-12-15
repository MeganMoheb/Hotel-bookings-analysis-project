"""
Q2: How does lead time affect cancellation rate?
Charts: charts/q02_lead_time_distribution.png, charts/q02_lead_time_cancellation_rate.png
"""
import pandas as pd
import matplotlib.pyplot as plt
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

bins = [-1, 7, 30, 90, 180, 365, float("inf")]
labels = ["0-7 days", "8-30 days", "31-90 days", "91-180 days", "181-365 days", "365+ days"]
clean["lead_time_group"] = pd.cut(clean["lead_time"], bins=bins, labels=labels)

lead_analysis = clean.groupby("lead_time_group", observed=False).agg(
    total_bookings=("is_canceled", "count"),
    canceled_bookings=("is_canceled", "sum"),
)
lead_analysis["cancellation_rate"] = (
    lead_analysis["canceled_bookings"] / lead_analysis["total_bookings"]
) * 100

print("Lead time cancellation analysis:")
print(lead_analysis.round(2).to_string())

fig, axes = plt.subplots(1, 2, figsize=(15, 5))

axes[0].hist(clean["lead_time"], bins=30, color="#4C78A8", edgecolor="white")
axes[0].set_title("Distribution of Lead Time")
axes[0].set_xlabel("Lead Time (Days)")
axes[0].set_ylabel("Number of Bookings")
axes[0].grid(axis="y", alpha=0.25)

axes[1].plot(labels, lead_analysis["cancellation_rate"], marker="o", linewidth=2, color="#E45756")
axes[1].set_title("Cancellation Rate by Lead Time")
axes[1].set_xlabel("Lead Time Group")
axes[1].set_ylabel("Cancellation Rate (%)")
axes[1].tick_params(axis="x", rotation=35)
axes[1].grid(True, alpha=0.3)

fig.suptitle("Q2: Lead Time vs Cancellation", fontsize=14, fontweight="bold")
fig.tight_layout()
out = CHARTS_DIR / "q02_lead_time_cancellation.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
