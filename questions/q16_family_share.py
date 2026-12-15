"""
Q16: What is the share of family bookings, and which hotel attracts them more?
Charts: charts/q16_family_share.png

Source: adapted from hotel_analysis.ipynb (last 3 questions).
"""
import matplotlib.pyplot as plt
import pandas as pd
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

overall = clean["is_family"].mean() * 100

by_hotel = clean.groupby("hotel")["is_family"].agg(["sum", "mean"])
by_hotel["mean"] *= 100
by_hotel.columns = ["family_bookings", "family_share_%"]
by_hotel["share_of_all_families_%"] = (
    by_hotel["family_bookings"] / by_hotel["family_bookings"].sum() * 100
)

print(f"Q16 - Families overall: {overall:.1f}%")
print(by_hotel.round(2).to_string())
print()

breakdown = pd.DataFrame({
    "With children": clean.groupby("hotel")["children"].apply(lambda s: (s > 0).mean() * 100),
    "With babies": clean.groupby("hotel")["babies"].apply(lambda s: (s > 0).mean() * 100),
}).round(2)
print("Share of bookings with children/babies by hotel (%):")
print(breakdown.to_string())

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Family share % by hotel
ax = axes[0]
bars = ax.bar(by_hotel.index.astype(str), by_hotel["family_share_%"],
              color=["#76B7B2", "#F28E83"], edgecolor="white")
ax.set_title("Q16: Family Bookings Share by Hotel")
ax.set_ylabel("Family share (%)")
ax.set_ylim(0, max(by_hotel["family_share_%"]) * 1.25)
ax.bar_label(bars, labels=[f"{v:.1f}%" for v in by_hotel["family_share_%"]], padding=3)
ax.grid(axis="y", alpha=0.25)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# With children / babies
breakdown.plot(kind="bar", ax=axes[1], color=["#76B7B2", "#E9C46A"], edgecolor="white")
axes[1].set_title("Q16: Bookings with Children / Babies by Hotel (%)")
axes[1].set_ylabel("Share of bookings (%)")
axes[1].tick_params(axis="x", rotation=0)
axes[1].grid(axis="y", alpha=0.25)
axes[1].spines["top"].set_visible(False)
axes[1].spines["right"].set_visible(False)
for container in axes[1].containers:
    axes[1].bar_label(container, fmt="%.1f", padding=3, fontsize=9)

fig.suptitle(f"Q16: Family Bookings — Overall {overall:.1f}% are families", fontsize=13, fontweight="bold")
fig.tight_layout()
out = CHARTS_DIR / "q16_family_share.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
