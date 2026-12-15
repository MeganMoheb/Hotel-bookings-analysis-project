"""
Q19: How do special requests and booking changes relate to cancellation and ADR?
Chart: charts/q19_special_requests_booking_changes.png

Source: extracted/cleaned from notebooks/project.ipynb (existing team work).
"""
import matplotlib.pyplot as plt
import numpy as np
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

cols = ["total_of_special_requests", "booking_changes", "is_canceled", "adr"]
corr = clean[cols].corr().round(4)
print("Correlation matrix:")
print(corr.to_string())

sr = (
    clean.groupby("total_of_special_requests")
    .agg(
        bookings=("is_canceled", "count"),
        cancel_rate=("is_canceled", "mean"),
        avg_adr=("adr", "mean"),
    )
    .reset_index()
)
sr["cancel_rate_%"] = (sr["cancel_rate"] * 100).round(2)
sr["avg_adr"] = sr["avg_adr"].round(2)
print("\nSummary by total_of_special_requests:")
print(sr[["total_of_special_requests", "bookings", "cancel_rate_%", "avg_adr"]].to_string(index=False))

bc = (
    clean.groupby("booking_changes")
    .agg(
        bookings=("is_canceled", "count"),
        cancel_rate=("is_canceled", "mean"),
        avg_adr=("adr", "mean"),
    )
    .reset_index()
)
bc["cancel_rate_%"] = (bc["cancel_rate"] * 100).round(2)
bc["avg_adr"] = bc["avg_adr"].round(2)
print("\nSummary by booking_changes:")
print(bc[["booking_changes", "bookings", "cancel_rate_%", "avg_adr"]].to_string(index=False))

adr_summary = clean.groupby("is_canceled")["adr"].agg(["mean", "median", "std"]).round(2)
adr_summary = adr_summary.rename(index={0: "Not canceled", 1: "Canceled"})
print("\nADR summary by cancellation status:")
print(adr_summary.to_string())

fig, axes = plt.subplots(2, 3, figsize=(16, 9))

ax = axes[0, 0]
image = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(range(len(cols)))
ax.set_xticklabels(cols, rotation=45, ha="right")
ax.set_yticks(range(len(cols)))
ax.set_yticklabels(cols)
ax.set_title("Q19: Correlation matrix")
for i in range(len(cols)):
    for j in range(len(cols)):
        ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", color="black", fontsize=9)
fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)

ax = axes[0, 1]
ax.plot(sr["total_of_special_requests"], sr["cancel_rate_%"], marker="o", color="#4C78A8")
ax.set_title("Special requests vs cancellation rate")
ax.set_xlabel("Total special requests")
ax.set_ylabel("Cancellation rate (%)")
ax.grid(alpha=0.25)

ax = axes[0, 2]
ax.plot(sr["total_of_special_requests"], sr["avg_adr"], marker="o", color="#54A24B")
ax.set_title("Special requests vs ADR")
ax.set_xlabel("Total special requests")
ax.set_ylabel("Average ADR")
ax.grid(alpha=0.25)

ax = axes[1, 0]
ax.plot(bc["booking_changes"], bc["cancel_rate_%"], marker="o", color="#E45756")
ax.set_title("Booking changes vs cancellation rate")
ax.set_xlabel("Booking changes")
ax.set_ylabel("Cancellation rate (%)")
ax.grid(alpha=0.25)

ax = axes[1, 1]
ax.plot(bc["booking_changes"], bc["avg_adr"], marker="o", color="#F58518")
ax.set_title("Booking changes vs ADR")
ax.set_xlabel("Booking changes")
ax.set_ylabel("Average ADR")
ax.grid(alpha=0.25)

ax = axes[1, 2]
adr_groups = [clean.loc[clean["is_canceled"] == 0, "adr"], clean.loc[clean["is_canceled"] == 1, "adr"]]
ax.boxplot(adr_groups, labels=["Not canceled", "Canceled"], showfliers=False)
ax.set_title("ADR distribution by cancellation status")
ax.set_ylabel("ADR")
ax.grid(axis="y", alpha=0.25)

fig.suptitle("Q19: Special requests / booking changes / cancellation / ADR", fontsize=14, fontweight="bold")
fig.tight_layout()
out = CHARTS_DIR / "q19_special_requests_booking_changes.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)
