"""
Q17: Repeated vs new guests — cancellations and value.
Charts: charts/q17_repeated_vs_new_guests.png

Source: adapted from hotel_analysis.ipynb (last 3 questions).
"""
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

# Actual stays only: not canceled and at least one night
stays = clean[(clean["is_canceled"] == 0) & (clean["total_nights"] > 0)].copy()

cancel = clean.groupby("guest_type")["is_canceled"].mean() * 100

value = stays.groupby("guest_type").agg(
    avg_adr=("adr", "mean"),
    avg_revenue_per_booking=("booking_revenue", "mean"),
    avg_nights=("total_nights", "mean"),
)
q20 = value.join(cancel.rename("cancel_rate_%")).round(2)
q20["bookings"] = clean["guest_type"].value_counts()

print("Q17 - Repeated vs New guests:")
print(q20.to_string())
print()

order = ["New", "Repeated"]


plot_colors = [
    ["#F28E83", "#91C9A5"],  # Cancellation rate
    ["#76B7B2", "#5B9BD5"],  # ADR
    ["#E9C46A", "#D18B72"],  # Revenue per booking
    ["#A8BFA3", "#A99BCB"],  # Average nights
]


fig, axes = plt.subplots(2, 2, figsize=(14, 9))

metrics = [
    ("cancel_rate_%", "Cancellation Rate (%)", plot_colors[0]),
    ("avg_adr", "Average ADR", plot_colors[1]),
    ("avg_revenue_per_booking", "Average Revenue per Booking", plot_colors[2]),
    ("avg_nights", "Average Nights per Stay", plot_colors[3]),
]

for ax, (col, title, colors) in zip(axes.flat, metrics):
    vals = q20.reindex(order)[col]
    bars = ax.bar(vals.index.astype(str), vals.values, color=colors, edgecolor="white")
    ax.set_title(title)
    ax.grid(axis="y", alpha=0.25)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f", padding=3, fontsize=9)

fig.suptitle("Q17: Repeated vs New Guests — Cancellations and Value", fontsize=13, fontweight="bold")
fig.tight_layout()
out = CHARTS_DIR / "q17_repeated_vs_new_guests.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
