"""
Q8: Which reserved room type has the highest ADR?
Chart: charts/q08_adr_by_room_type.png
"""
import matplotlib.pyplot as plt
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

adr_by_room = clean.groupby("reserved_room_type")["adr"].mean().sort_values(ascending=False)
print("Average ADR by reserved room type:")
print(adr_by_room.round(2).to_string())
print(f"\nHighest ADR room type: {adr_by_room.idxmax()} ({adr_by_room.max():.2f})")

fig, ax = plt.subplots(figsize=(10, 6))
fig.patch.set_facecolor("#F5F7FB")
colors = ["#F6BD16" if i == 0 else "#5B8FF9" for i in range(len(adr_by_room))]
bars = ax.bar(adr_by_room.index.astype(str), adr_by_room.values, color=colors, edgecolor="white", linewidth=1, width=0.6)
ax.set_title("Q8: Average ADR by Reserved Room Type", fontsize=15, fontweight="bold", pad=18)
ax.set_xlabel("Reserved Room Type")
ax.set_ylabel("Average ADR")
ax.bar_label(bars, labels=[f"{v:,.2f}" for v in adr_by_room.values], padding=4, fontsize=10)
ax.grid(axis="y", linestyle="--", alpha=0.25)
ax.set_axisbelow(True)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
fig.tight_layout()
out = CHARTS_DIR / "q08_adr_by_room_type.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
