"""
Q14: Which 10 countries book the most, and which of them bring the highest value?
Charts: charts/q14_top_countries.png, charts/q14_top_countries_map.png
"""
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
from data_prep import load_clean, CHARTS_DIR

clean = load_clean()

COUNTRY_NAMES = {
    "PRT": "Portugal", "GBR": "United Kingdom", "FRA": "France", "ESP": "Spain",
    "DEU": "Germany", "ITA": "Italy", "IRL": "Ireland", "BEL": "Belgium",
    "BRA": "Brazil", "NLD": "Netherlands", "USA": "United States",
    "CHE": "Switzerland", "AUT": "Austria", "CN": "China", "CHN": "China",
    "SWE": "Sweden", "POL": "Poland", "ISR": "Israel", "RUS": "Russia",
    "NOR": "Norway", "ROU": "Romania", "DNK": "Denmark", "AUS": "Australia",
}

known = clean[clean["country"] != "Unknown"].copy()
known["nights"] = known["stays_in_weekend_nights"] + known["stays_in_week_nights"]
known["revenue"] = known["adr"] * known["nights"]
known["revenue_realized"] = np.where(known["is_canceled"] == 0, known["revenue"], 0)

countries = (
    known.groupby("country")
    .agg(
        bookings=("is_canceled", "count"),
        cancel_rate=("is_canceled", "mean"),
        avg_adr=("adr", "mean"),
        total_revenue=("revenue_realized", "sum"),
    )
    .reset_index()
)
countries["share_%"] = (countries["bookings"] / len(clean) * 100).round(2)
countries["cancel_rate_%"] = (countries["cancel_rate"] * 100).round(2)
countries["avg_adr"] = countries["avg_adr"].round(2)
countries["total_revenue"] = countries["total_revenue"].round(0)
countries["name"] = countries["country"].map(COUNTRY_NAMES).fillna(countries["country"])

top10 = countries.sort_values("bookings", ascending=False).head(10).reset_index(drop=True)
print("Top 10 countries by number of bookings:")
print(top10[["name", "country", "bookings", "share_%", "cancel_rate_%", "avg_adr", "total_revenue"]].to_string(index=False))

best_rev = top10.loc[top10["total_revenue"].idxmax()]
best_adr = top10.loc[top10["avg_adr"].idxmax()]
print(f"\nHighest total revenue among top 10: {best_rev['name']} ({best_rev['total_revenue']:,.0f})")
print(f"Highest average ADR among top 10:   {best_adr['name']} ({best_adr['avg_adr']:.2f})")
print(f"Top 10 countries cover {top10['bookings'].sum() / len(known) * 100:.1f}% of bookings with a known country")

fig, axes = plt.subplots(1, 3, figsize=(20, 6))
labels = top10["name"]

b = axes[0].barh(labels, top10["bookings"], color="#4C78A8")
axes[0].invert_yaxis()
axes[0].bar_label(b, padding=3)
axes[0].set_title("Bookings (top 10 countries)")
axes[0].set_xlabel("Bookings")

b = axes[1].barh(labels, top10["total_revenue"], color="#54A24B")
axes[1].invert_yaxis()
axes[1].bar_label(b, labels=[f"{v/1e6:.2f}M" for v in top10["total_revenue"]], padding=3)
axes[1].set_title("Realized revenue (non-canceled)")
axes[1].set_xlabel("Revenue")

axes[2].scatter(top10["bookings"], top10["avg_adr"],
                s=top10["total_revenue"] / top10["total_revenue"].max() * 1500,
                alpha=0.6, color="#E45756")
for _, r in top10.iterrows():
    axes[2].annotate(r["country"], (r["bookings"], r["avg_adr"]), ha="center", va="center", fontsize=9)
axes[2].set_title("Bookings vs avg ADR (bubble = revenue)")
axes[2].set_xlabel("Bookings")
axes[2].set_ylabel("Average ADR")
axes[2].grid(alpha=0.25)

fig.suptitle("Q14: Top 10 Countries by Bookings and Value", fontsize=14, fontweight="bold")
fig.tight_layout()
out = CHARTS_DIR / "q14_top_countries.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved:", out)

# ================= World Map =================
fig_map = px.choropleth(
    top10,
    locations="country",
    color="bookings",
    hover_name="name",
    hover_data={
        "country": False,
        "bookings": True,
        "share_%": True,
        "cancel_rate_%": True,
        "avg_adr": True,
        "total_revenue": True,
    },
    color_continuous_scale="Blues",
    scope="world",
    title="Q14: Top 10 Booking Countries (World Map)",
)
fig_map.update_layout(
    title_font=dict(size=16, color="#0A101E"),
    geo=dict(
        showland=True,
        landcolor="#E5E7EB",
        showocean=True,
        oceancolor="#FFFFFF",
        showcountries=True,
        countrycolor="#9CA3AF",
        showframe=False,
        showcoastlines=True,
        coastlinecolor="#6B7280",
        projection_type="natural earth",
    ),
    coloraxis_colorbar=dict(title="Bookings"),
    margin=dict(l=0, r=0, t=40, b=0),
)

map_out = CHARTS_DIR / "q14_top_countries_map.png"
try:
    fig_map.write_image(str(map_out), width=1100, height=650, scale=2)
    print("Saved:", map_out)
except Exception as e:
    print("World map image skipped (offline or image engine unavailable):", str(e)[:120])
