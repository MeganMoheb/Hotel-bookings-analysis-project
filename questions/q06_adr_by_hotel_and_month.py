
"""
Q6: What is the average daily rate (ADR) for each hotel, and how does it change by month?
Charts: charts/q06_adr_by_hotel.png, charts/q06_adr_monthly_trend.png
"""
import matplotlib.pyplot as plt
import pandas as pd
from data_prep import load_clean, CHARTS_DIR, MONTHS

clean = load_clean()

# Consistent hotel colors across the project
hotel_colors = {
    "City Hotel": "#76B7B2",    # Teal
    "Resort Hotel": "#F28E83"   # Soft Coral
}

# Part 1: Average ADR by hotel
hotel_adr = clean.groupby("hotel")["adr"].mean().sort_values(ascending=False)

print("Average ADR by hotel:")
print(hotel_adr.round(2).to_string())

fig, ax = plt.subplots(figsize=(7, 5))

bars = ax.bar(
    hotel_adr.index,
    hotel_adr.values,
    color=[hotel_colors[h] for h in hotel_adr.index],
    edgecolor="white"
)

ax.set_title("Q6: Average Daily Rate by Hotel")
ax.set_xlabel("Hotel")
ax.set_ylabel("Average Daily Rate (ADR)")
ax.bar_label(
    bars,
    labels=[f"{v:.2f}" for v in hotel_adr.values],
    padding=3
)
ax.grid(axis="y", alpha=0.25)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()
out1 = CHARTS_DIR / "q06_adr_by_hotel.png"
fig.savefig(out1, dpi=300, bbox_inches="tight")
plt.close(fig)

print("Saved:", out1)


# Part 2: Monthly ADR trend by hotel
monthly_adr = (
    clean.groupby(["arrival_date_month", "hotel"], observed=False)["adr"]
    .mean()
    .reset_index()
)

monthly_adr["arrival_date_month"] = pd.Categorical(
    monthly_adr["arrival_date_month"],
    categories=MONTHS,
    ordered=True
)

monthly_adr = monthly_adr.sort_values(
    ["arrival_date_month", "hotel"]
)

fig, ax = plt.subplots(figsize=(12, 6))

for hotel, color in hotel_colors.items():
    h = monthly_adr[monthly_adr["hotel"] == hotel]

    if h.empty:
        continue

    ax.plot(
        h["arrival_date_month"].astype(str),
        h["adr"],
        marker="o",
        markersize=6,
        linewidth=2.5,
        label=hotel,
        color=color
    )

ax.set_title("Q6: Monthly ADR Trend by Hotel")
ax.set_xlabel("Arrival Month")
ax.set_ylabel("Average Daily Rate (ADR)")
ax.tick_params(axis="x", rotation=45)
ax.legend(title="Hotel")
ax.grid(True, alpha=0.3)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()
out2 = CHARTS_DIR / "q06_adr_monthly_trend.png"
fig.savefig(out2, dpi=300, bbox_inches="tight")
plt.close(fig)

print("Saved:", out2)


print("\nMonthly average ADR (pivot):")

pivot = monthly_adr.pivot(
    index="arrival_date_month",
    columns="hotel",
    values="adr"
).round(2)

print(pivot.to_string())
