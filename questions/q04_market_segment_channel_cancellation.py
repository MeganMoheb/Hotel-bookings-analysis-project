"""
Q4: Which market segment and distribution channel have the highest cancellation rate?
Chart: charts/q04_market_segment_channel_cancellation.png
"""
import matplotlib.pyplot as plt
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

market_cancel = (
    clean.groupby("market_segment")["is_canceled"].mean().mul(100).sort_values(ascending=False)
)
channel_cancel = (
    clean.groupby("distribution_channel")["is_canceled"].mean().mul(100).sort_values(ascending=False)
)

print("Cancellation rate by market segment (%):")
print(market_cancel.round(2).to_string())
print("\nCancellation rate by distribution channel (%):")
print(channel_cancel.round(2).to_string())

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

market_cancel.plot(
    kind="bar",
    ax=axes[0],
    color="#76B7B2",
    edgecolor="white"
)

channel_cancel.plot(
    kind="bar",
    ax=axes[1],
    color="#F28E83",
    edgecolor="white"
)
axes[0].set_title("Cancellation Rate by Market Segment")
axes[0].set_xlabel("Market Segment")
axes[0].set_ylabel("Cancellation Rate (%)")
axes[0].tick_params(axis="x", rotation=35)
axes[0].grid(axis="y", alpha=0.25)


axes[1].set_title("Cancellation Rate by Distribution Channel")
axes[1].set_xlabel("Distribution Channel")
axes[1].set_ylabel("Cancellation Rate (%)")
axes[1].tick_params(axis="x", rotation=35)
axes[1].grid(axis="y", alpha=0.25)

for ax in axes:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

fig.suptitle("Q4: Cancellation Rate by Market Segment and Distribution Channel", fontsize=13, fontweight="bold")
fig.tight_layout()
out = CHARTS_DIR / "q04_market_segment_channel_cancellation.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)

print("\nHighest cancellation rate by market segment:", market_cancel.idxmax())
print("Highest cancellation rate by distribution channel:", channel_cancel.idxmax())
print("Saved:", out)
