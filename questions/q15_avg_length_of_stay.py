"""
Q15: What is the average length of stay per hotel and customer type?
Chart: charts/q15_avg_length_of_stay.png

Source: adapted from hotel_analysis.ipynb (last 3 questions).
"""
import matplotlib.pyplot as plt
import pandas as pd
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

# الإقامة الفعلية: حجوزات غير ملغية وعدد ليالي > 0
# Actual stays only: not canceled and at least one night
stays = clean[(clean["is_canceled"] == 0) & (clean["total_nights"] > 0)].copy()

avg_stay = (
    stays.pivot_table(index="customer_type", columns="hotel",
                      values="total_nights", aggfunc="mean")
    .round(2)
)
print("Q15 - Average length of stay (nights):")
print(avg_stay.to_string())
print()

fig, ax = plt.subplots(figsize=(9, 5))
colors = ["#76B7B2", "#F28E83"]
avg_stay.plot(kind="bar", ax=ax, color=colors)
ax.set_title("Q15: Average Length of Stay by Hotel and Customer Type")
ax.set_ylabel("Average nights")
ax.set_xlabel("Customer type")
ax.tick_params(axis="x", rotation=0)
ax.grid(axis="y", alpha=0.25)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
for container in ax.containers:
    ax.bar_label(container, fmt="%.1f", padding=3, fontsize=9)
fig.tight_layout()
out = CHARTS_DIR / "q15_avg_length_of_stay.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
