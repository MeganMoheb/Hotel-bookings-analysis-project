"""
Q5: Are customers who canceled before more likely to cancel again?
Chart: charts/q05_previous_cancellations.png
"""
import matplotlib.pyplot as plt
import numpy as np
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

clean["previous_cancel_group"] = np.where(
    clean["previous_cancellations"] > 0,
    "Canceled Before",
    "Never Canceled Before",
)

previous_cancel_rate = (
    clean.groupby("previous_cancel_group")["is_canceled"].mean().mul(100)
)
group_order = ["Never Canceled Before", "Canceled Before"]
previous_cancel_rate = previous_cancel_rate.reindex(group_order)

print("Cancellation rate by previous cancellation history (%):")
print(previous_cancel_rate.round(2).to_string())

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(previous_cancel_rate.index, previous_cancel_rate.values, color=["#4C78A8", "#E45756"])
ax.set_title("Q5: Cancellation Rate by Previous Cancellation History")
ax.set_xlabel("Previous Cancellation History")
ax.set_ylabel("Cancellation Rate (%)")
ax.bar_label(bars, labels=[f"{v:.2f}%" for v in previous_cancel_rate.values], padding=3)
ax.grid(axis="y", alpha=0.25)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
fig.tight_layout()
out = CHARTS_DIR / "q05_previous_cancellations.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)

if previous_cancel_rate["Canceled Before"] > previous_cancel_rate["Never Canceled Before"]:
    print("Customers with previous cancellations have a higher cancellation rate.")
else:
    print("Customers with previous cancellations do NOT have a higher cancellation rate.")
print("Saved:", out)
