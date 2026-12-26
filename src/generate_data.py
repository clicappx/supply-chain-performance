"""Create a synthetic catering supply chain. No real company data is used."""
import numpy as np
import pandas as pd

from .common import DATA

CATEGORIES = {  # typical unit price USD, illustrative kg CO2e per USD spent, food?
    "Meat & poultry": (7.5, 1.60, 1), "Dairy": (3.2, 1.10, 1), "Fresh produce": (2.1, .55, 1), "Bakery": (1.1, .45, 1),
    "Beverages": (.9, .40, 1), "Packaging": (.12, .70, 0), "Cleaning": (4.0, .50, 0), "Equipment": (38.0, .35, 0)}
SITES = [f"Site {i:02d}" for i in range(1, 13)]


def generate(n=12_000, seed=5):
    r = np.random.default_rng(seed)
    items = pd.DataFrame([(f"SKU{ci}{k}", c, round(v[0] * r.uniform(.6, 1.5), 3))
                          for ci, (c, v) in enumerate(CATEGORIES.items(), 1) for k in range(1, 6)],
                         columns=["item_id", "category", "budget_price"])
    suppliers = pd.DataFrame([(f"SUP{ci}{k}", c, round(r.uniform(.80, .985), 3), round(r.uniform(.002, .035), 4),
                               r.choice(["Valid", "Expired"], p=[.82, .18]))
                              for ci, c in enumerate(CATEGORIES, 1) for k in range(1, 5)],
                             columns=["supplier_id", "category", "_otif", "_defect", "audit_status"])
    site_f = dict(zip(SITES, r.normal(1.02, .06, len(SITES))))
    site_item = {(s, i): r.lognormal(0, .06) for s in SITES for i in items.item_id}
    i = r.integers(0, len(items), n)
    it = items.iloc[i].reset_index(drop=True)
    site = r.choice(SITES, n, p=(w := np.linspace(2, .7, len(SITES))) / w.sum())
    month = r.integers(1, 13, n)
    pick = r.choice([1, 2, 3, 4], n, p=[.45, .28, .17, .10])
    sup = [f"SUP{x[3]}{k}" for x, k in zip(it.item_id, pick)]
    on_contract = r.random(n) < .84
    price = it.budget_price * [site_f[s] * site_item[s, x] for s, x in zip(site, it.item_id)]
    price = price * np.where(on_contract, 1, 1.09) * (1 + .004 * month) * r.lognormal(0, .025, n)
    qty = np.maximum(1, (r.lognormal(np.log(2600), .5, n) / it.budget_price)).round(0)
    lookup = suppliers.set_index("supplier_id")
    otif = r.random(n) < lookup.loc[sup, "_otif"].to_numpy()
    po = pd.DataFrame({"po_line": np.arange(1, n + 1), "month": month, "site": site, "supplier_id": sup,
                       "item_id": it.item_id, "qty": qty, "unit_price": price.round(4),
                       "on_contract": on_contract.astype(int), "otif": otif.astype(int),
                       "defect_qty": r.binomial(qty.astype(int), lookup.loc[sup, "_defect"].to_numpy())})
    budget = po.groupby(["site", "item_id"], as_index=False).qty.sum()
    budget["budget_qty"] = (budget.qty * r.normal(.98, .07, len(budget))).round(0)
    budget = budget.merge(items[["item_id", "budget_price"]])[["site", "item_id", "budget_qty", "budget_price"]]
    factors = pd.DataFrame([(c, v[1], v[2]) for c, v in CATEGORIES.items()], columns=["category", "kgco2e_per_usd", "is_food"])
    return {"items": items[["item_id", "category"]], "suppliers": suppliers[["supplier_id", "category", "audit_status"]],
            "purchase_orders": po, "budget": budget, "emission_factors": factors}


def main():
    for name, d in generate().items():
        d.to_csv(DATA / f"{name}.csv", index=False)


if __name__ == "__main__":
    main()
