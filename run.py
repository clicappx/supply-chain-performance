"""Run the whole project: data, SQL, scorecard, charts, workbook and README figures."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import analysis, generate_data, workbook
from src.common import BLUE, DATA, GREY, ORANGE, REPORTS, save, update_readme

CAPTURE = .50  # assumed share of the price gap that negotiation can recover

generate_data.main()
con = analysis.load_database()
var = analysis.query(con, "budget_variance")
sup = analysis.score_suppliers(analysis.query(con, "supplier_performance"))
co2 = analysis.query(con, "emissions")
po = pd.read_csv(DATA / "purchase_orders.csv")
gap = analysis.harmonisation(po).merge(pd.read_csv(DATA / "items.csv"))
for d, n in ((var, "budget_variance"), (sup, "supplier_scores"), (gap.head(25), "price_gap_top25"), (co2, "emissions")):
    d.round(4).to_csv(REPORTS / f"{n}.csv", index=False)

fig, ax = plt.subplots(figsize=(8, 4.8))
y = np.arange(len(var))[::-1]
ax.barh(y + .2, var.price_effect / 1e3, .37, color=BLUE, label="Price effect")
ax.barh(y - .2, var.volume_effect / 1e3, .37, color=ORANGE, label="Volume effect")
ax.axvline(0, color=GREY, lw=1); ax.set_yticks(y, var.category); ax.grid(axis="y", visible=False)
ax.set_xlabel("Difference from budget (USD thousand)"); ax.legend(loc="upper center", bbox_to_anchor=(.5, -.14), ncol=2)
ax.set_title("Spend against budget: price and volume (synthetic data)")
save(fig, "budget_variance.png")

fig, ax = plt.subplots(figsize=(8, 5))
for flag, c, mk, lab in ((False, BLUE, "o", "No review needed"), (True, ORANGE, "^", "Needs review")):
    d = sup[sup.review == flag]
    ax.scatter(d.spend / 1e6, d.score, s=70, c=c, marker=mk, edgecolor="white", linewidth=1.2, label=lab, zorder=3)
for x in sup[sup.review].nsmallest(3, "score").itertuples():
    ax.annotate(x.supplier_id, (x.spend / 1e6, x.score), (-8, -3), textcoords="offset points",
                fontsize=9, ha="right")
ax.set_xlabel("Annual spend (USD million)"); ax.set_ylabel("Supplier score (0-100)"); ax.set_ylim(0, 105)
ax.legend(loc="lower right"); ax.set_title("Supplier score and spend (synthetic data)")
save(fig, "supplier_map.png")

g = gap.groupby("category").gap.sum().sort_values() * CAPTURE / 1e3
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.barh(g.index, g, .62, color=BLUE)
for i, v in enumerate(g):
    ax.text(v, i, f"  {v:,.0f}", va="center")
ax.margins(x=.12); ax.grid(axis="y", visible=False); ax.set_xlabel("Potential annual saving (USD thousand)")
ax.set_title("Saving from aligning prices between sites (synthetic data)")
save(fig, "price_alignment.png")

workbook.build(sup)
budget, actual = var.budget.sum(), var.actual.sum()
off = po[po.on_contract == 0].eval("qty * unit_price").sum() / po.eval("qty * unit_price").sum()
rev, top = sup[sup.review], co2.iloc[0]
update_readme(f"""
| Question | Result on the synthetic data |
|---|---|
| Is spend on budget? | ${actual/1e6:.1f}M against ${budget/1e6:.1f}M ({actual/budget-1:+.1%}): price adds ${var.price_effect.sum()/1e6:.2f}M and volume adds ${var.volume_effect.sum()/1e6:.2f}M |
| How reliable are deliveries? | {po.otif.mean():.1%} of order lines arrive on time and in full |
| How much is bought outside contracts? | {off:.1%} of spend |
| Which suppliers need a review? | {len(rev)} of {len(sup)}, covering {rev.spend.sum()/sup.spend.sum():.0%} of spend |
| What could aligned prices save? | ${gap.gap.sum()*CAPTURE/1e6:.2f}M a year, assuming half of the gap to the median price is recovered |
| Which category emits the most? | {top.category}: {top.tonnes_co2e/co2.tonnes_co2e.sum():.0%} of estimated emissions from {top.spend/co2.spend.sum():.0%} of spend |
""")
print("Done")
