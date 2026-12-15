"""
Q1: What is the cancellation rate by hotel type?
Chart: charts/q01_cancellation_by_hotel.png
"""
from pathlib import Path
import matplotlib.pyplot as plt
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

cancellation_by_hotel = clean.groupby("hotel").agg(
    total_bookings=("is_canceled", "count"),
    canceled_bookings=("is_canceled", "sum"),
)
cancellation_by_hotel["cancellation_rate"] = (
    cancellation_by_hotel["canceled_bookings"] / cancellation_by_hotel["total_bookings"]
) * 100

print("Cancellation by hotel type:")
print(cancellation_by_hotel.round(2).to_string())

fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(
    cancellation_by_hotel.index,
    cancellation_by_hotel["cancellation_rate"],
    color=["#76B7B2", "#F28E83"],
    edgecolor="white"
)
ax.set_title("Q1: Cancellation Rate by Hotel Type")
ax.set_xlabel("Hotel Type")
ax.set_ylabel("Cancellation Rate (%)")
ax.set_ylim(0, max(cancellation_by_hotel["cancellation_rate"]) * 1.25)
for i, (hotel, row) in enumerate(cancellation_by_hotel.iterrows()):
    ax.text(i, row["cancellation_rate"] + 0.5, f"{row['cancellation_rate']:.2f}%", ha="center")
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
out = CHARTS_DIR / "q01_cancellation_by_hotel.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
