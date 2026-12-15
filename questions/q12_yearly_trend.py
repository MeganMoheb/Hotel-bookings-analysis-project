"""
Q12: What is the overall booking trend year over year?
Chart: charts/q12_yearly_trend.png
"""
import matplotlib.pyplot as plt
import pandas as pd
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

yearly = (
    clean.groupby(["arrival_date_year", "hotel"]).size().unstack("hotel").fillna(0).astype(int)
)
yearly["total"] = yearly.sum(axis=1)
print("Bookings per year:")
print(yearly.to_string())

ts = (
    clean.groupby([clean["arrival_date"].dt.to_period("M"), "hotel"]).size().unstack("hotel").fillna(0)
)
ts.index = ts.index.to_timestamp()

jul_aug = clean[clean["arrival_month_num"].isin([7, 8])]
ja_year = jul_aug.groupby("arrival_date_year").agg(
    jul_aug_bookings=("is_canceled", "size"),
    cancel_rate_pct=("is_canceled", lambda s: s.mean() * 100),
).round(2)
print("\nJuly+August (fair YoY comparison):")
print(ja_year.to_string())

fig, axes = plt.subplots(1, 3, figsize=(18, 5))

yearly[["City Hotel", "Resort Hotel"]].plot(kind="bar", ax=axes[0], color=["#4C78A8", "#F58518"])
axes[0].set_title("Total bookings per year by hotel")
axes[0].set_xlabel("Year")
axes[0].set_ylabel("Bookings")
axes[0].tick_params(axis="x", rotation=0)
axes[0].grid(axis="y", alpha=0.25)

ts.plot(ax=axes[1], marker="o", color=["#4C78A8", "#F58518"])
axes[1].set_title("Monthly bookings over time")
axes[1].set_xlabel("Arrival month")
axes[1].set_ylabel("Bookings")
axes[1].grid(alpha=0.25)

bars = axes[2].bar(ja_year.index.astype(str), ja_year["jul_aug_bookings"], color="#54A24B")
axes[2].bar_label(bars, padding=3)
axes[2].set_title("July + August bookings (fair YoY comparison)")
axes[2].set_xlabel("Year")
axes[2].set_ylabel("Bookings")
axes[2].grid(axis="y", alpha=0.25)

fig.suptitle("Q12: Booking Trend Year over Year", fontsize=14, fontweight="bold")
fig.tight_layout()
out = CHARTS_DIR / "q12_yearly_trend.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
