"""
Q18: What % of bookings got a different room than reserved, and does it affect cancellation?
Chart: charts/q18_room_change_vs_cancellation.png

Source: extracted/cleaned from notebooks/project.ipynb (existing team work).
"""
import pandas as pd
import matplotlib.pyplot as plt
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

pct_changed = clean["room_changed"].mean() * 100
print(f"Q18: Percentage of bookings where room type changed: {pct_changed:.2f}%")

room_summary = (
    clean.groupby("room_changed")
    .agg(
        bookings=("is_canceled", "count"),
        canceled=("is_canceled", "sum"),
        cancel_rate=("is_canceled", "mean"),
    )
    .reset_index()
)
room_summary["room_changed"] = room_summary["room_changed"].map({False: "Same room", True: "Different room"})
room_summary["cancel_rate_%"] = (room_summary["cancel_rate"] * 100).round(2)
room_summary["share_%"] = (room_summary["bookings"] / len(clean) * 100).round(2)

print("\nSummary:")
print(room_summary[["room_changed", "bookings", "share_%", "canceled", "cancel_rate_%"]].to_string(index=False))

ct_pct = (
    clean.assign(room_changed=clean["room_changed"].map({False: "Same room", True: "Different room"}),
                is_canceled=clean["is_canceled"].map({0: "Not canceled", 1: "Canceled"}))
    .pipe(lambda d: pd.crosstab(d["room_changed"], d["is_canceled"], normalize="index") * 100)
)
print("\nCancel rate within each group (%):")
print(ct_pct.round(2).to_string())

order = ["Same room", "Different room"]
plot_data = room_summary.set_index("room_changed").reindex(order)
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
charts = [
    ("share_%", "Share of bookings (%)", "#4C78A8"),
    ("cancel_rate_%", "Cancellation rate (%)", "#E45756"),
]
for ax, (col, title, color) in zip(axes, charts):
    ax.bar(plot_data.index, plot_data[col], color=color)
    ax.set_title(title)
    ax.set_ylabel("%")
    for i, val in enumerate(plot_data[col]):
        ax.text(i, val + 0.5, f"{val:.2f}%", ha="center")
fig.suptitle("Q18: Room type changed vs kept (reserved vs assigned)")
fig.tight_layout()
out = CHARTS_DIR / "q18_room_change_vs_cancellation.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
