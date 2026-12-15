"""
Q9: How much revenue is lost because of cancellations?
Chart: charts/q09_lost_revenue.png
"""
import matplotlib.pyplot as plt
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

total_lost_revenue = clean["lost_revenue"].sum()
total_realized_revenue = clean["realized_revenue"].sum()
total_potential = total_lost_revenue + total_realized_revenue
lost_pct = (total_lost_revenue / total_potential * 100) if total_potential else 0

print(f"Total realized revenue: {total_realized_revenue:,.2f}")
print(f"Total lost revenue (canceled): {total_lost_revenue:,.2f}")
print(f"Lost revenue share: {lost_pct:.2f}%")

fig, ax = plt.subplots(figsize=(11, 5))
fig.patch.set_facecolor("#F5F7FB")
ax.set_facecolor("#F5F7FB")
ax.axis("off")
ax.text(0.5, 0.83, "TOTAL ESTIMATED LOST REVENUE", transform=ax.transAxes,
        ha="center", va="center", fontsize=16, fontweight="bold", color="#34495E")
ax.text(0.5, 0.52, f"{total_lost_revenue:,.2f}", transform=ax.transAxes,
        ha="center", va="center", fontsize=34, fontweight="bold", color="#E85D75",
        bbox=dict(boxstyle="round,pad=0.7", facecolor="white", edgecolor="#E85D75", linewidth=2))
ax.text(0.5, 0.20, f"Estimated revenue lost from canceled bookings ({lost_pct:.2f}% of potential revenue)",
        transform=ax.transAxes, ha="center", va="center", fontsize=12, color="#64748B")
fig.suptitle("Q9: Cancellation Revenue Impact", fontsize=17, fontweight="bold", y=0.98)
out = CHARTS_DIR / "q09_lost_revenue.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
