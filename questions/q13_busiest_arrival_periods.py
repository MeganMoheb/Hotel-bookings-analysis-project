"""
Q13: Which weeks and days of the month are busiest for arrivals?
Chart: charts/q13_busiest_arrival_periods.png
"""
import pandas as pd
import matplotlib.pyplot as plt
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

daily = clean.groupby("arrival_date").size()
full_range = pd.date_range(daily.index.min(), daily.index.max(), freq="D")
daily = daily.reindex(full_range, fill_value=0)

daily_df = daily.rename("arrivals").to_frame()
daily_df["day_of_month"] = daily_df.index.day
daily_df["week"] = daily_df.index.isocalendar().week.astype(int)
daily_df["weekday"] = daily_df.index.day_name()

by_day = daily_df.groupby("day_of_month")["arrivals"].mean().round(1)
by_week = daily_df.groupby("week")["arrivals"].mean().round(1)
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
by_weekday = daily_df.groupby("weekday")["arrivals"].mean().reindex(order).round(1)

print("Top 5 busiest days of the month (avg daily arrivals):")
print(by_day.sort_values(ascending=False).head(5).to_string())
print("\nTop 5 busiest weeks of the year (avg daily arrivals):")
print(by_week.sort_values(ascending=False).head(5).to_string())
print("\nQuietest 5 weeks:")
print(by_week.sort_values().head(5).to_string())
print("\nAvg daily arrivals by weekday:")
print(by_weekday.to_string())

fig, axes = plt.subplots(1, 3, figsize=(19, 5))

top_days = by_day.nlargest(5).index
axes[0].bar(by_day.index, by_day.values,
            color=["#E45756" if d in top_days else "#4C78A8" for d in by_day.index])
axes[0].set_title("Avg daily arrivals by day of month (red = top 5)")
axes[0].set_xlabel("Day of month")
axes[0].set_ylabel("Avg arrivals / day")
axes[0].grid(axis="y", alpha=0.25)

axes[1].plot(by_week.index, by_week.values, marker="o", color="#E45756")
axes[1].set_title("Avg daily arrivals by week of year")
axes[1].set_xlabel("Week number")
axes[1].set_ylabel("Avg arrivals / day")
axes[1].grid(alpha=0.25)

axes[2].bar(by_weekday.index.str[:3], by_weekday.values, color="#54A24B")
axes[2].set_title("Avg daily arrivals by weekday")
axes[2].set_xlabel("Weekday")
axes[2].grid(axis="y", alpha=0.25)

fig.suptitle("Q13: Busiest Arrival Periods", fontsize=14, fontweight="bold")
fig.tight_layout()
out = CHARTS_DIR / "q13_busiest_arrival_periods.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
