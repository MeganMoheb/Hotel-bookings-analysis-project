"""
Q11: Which months are peak and low season for each hotel?
Chart: charts/q11_seasonality.png
"""
import matplotlib.pyplot as plt
from data_prep import load_clean, CHARTS_DIR, MONTHS

clean = load_clean()

monthly = (
    clean.groupby(["hotel", "arrival_date_year", "arrival_month_num"]).size()
    .rename("bookings").reset_index()
)
season = (
    monthly.groupby(["hotel", "arrival_month_num"])["bookings"].mean().round(0).reset_index()
)
season["month"] = season["arrival_month_num"].apply(lambda m: MONTHS[m - 1])
adr_month = (
    clean.groupby(["hotel", "arrival_month_num"])["adr"].mean().round(2).rename("avg_adr").reset_index()
)
season = season.merge(adr_month, on=["hotel", "arrival_month_num"])

for hotel, g in season.groupby("hotel"):
    g = g.sort_values("bookings", ascending=False)
    print(f"\n=== {hotel} ===")
    print("Peak season (top 3):", ", ".join(g.head(3)["month"]))
    print("Low season  (bottom 3):", ", ".join(g.tail(3)["month"]))
    print(g[["month", "bookings", "avg_adr"]].to_string(index=False))

fig, axes = plt.subplots(1, 2, figsize=(15, 5), sharey=True)
for ax, (hotel, g) in zip(axes, season.groupby("hotel")):
    g = g.sort_values("arrival_month_num")
    ax.plot(g["month"].str[:3], g["bookings"], marker="o", color="#4C78A8")
    peak = g.nlargest(3, "bookings")
    low = g.nsmallest(3, "bookings")
    ax.scatter(peak["month"].str[:3], peak["bookings"], color="#E45756", s=120, zorder=3, label="Peak")
    ax.scatter(low["month"].str[:3], low["bookings"], color="#54A24B", s=120, zorder=3, label="Low")
    ax.set_title(hotel)
    ax.set_xlabel("Month")
    ax.set_ylabel("Avg bookings per month")
    ax.grid(alpha=0.25)
    ax.legend()

fig.suptitle("Q11: Peak vs Low Season by Hotel", fontsize=14, fontweight="bold")
fig.tight_layout()
out = CHARTS_DIR / "q11_seasonality.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
