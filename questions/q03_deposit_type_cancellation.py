"""
Q3: What is the cancellation rate by deposit type?
Chart: charts/q03_deposit_type_cancellation.png
"""
import matplotlib.pyplot as plt
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

deposit = clean.groupby("deposit_type").agg(
    total_bookings=("is_canceled", "count"),
    canceled_bookings=("is_canceled", "sum"),
)
deposit["cancellation_rate"] = (deposit["canceled_bookings"] / deposit["total_bookings"]) * 100
deposit = deposit.sort_values("cancellation_rate", ascending=False)

print("Cancellation rate by deposit type (%):")
print(deposit.round(2).to_string())

fig, ax = plt.subplots(figsize=(8, 5))

deposit_colors = {
    "Non Refund": "#F28E83",
    "Refundable": "#E9C46A",
    "No Deposit": "#76B7B2"
}

bars = ax.bar(
    deposit.index.astype(str),
    deposit["cancellation_rate"],
    color=[deposit_colors.get(str(x), "#A99BCB") for x in deposit.index],
    edgecolor="white"
)
ax.set_title("Q3: Cancellation Rate by Deposit Type")
ax.set_xlabel("Deposit Type")
ax.set_ylabel("Cancellation Rate (%)")
ax.bar_label(bars, labels=[f"{v:.2f}%" for v in deposit["cancellation_rate"]], padding=3)
ax.grid(axis="y", alpha=0.25)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
fig.tight_layout()
out = CHARTS_DIR / "q03_deposit_type_cancellation.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
