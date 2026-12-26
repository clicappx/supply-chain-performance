"""Database loading, supplier scoring and price harmonisation."""
import sqlite3

import pandas as pd

from .common import DATA, ROOT

TABLES = ["items", "suppliers", "purchase_orders", "budget", "emission_factors"]
WEIGHTS = {"otif": .40, "quality": .30, "contract": .15, "audit": .15}


def load_database(frames=None):
    con = sqlite3.connect(":memory:")
    for t in TABLES:
        (frames[t] if frames else pd.read_csv(DATA / f"{t}.csv")).to_sql(t, con, index=False)
    return con


def query(con, name):
    return pd.read_sql((ROOT / "sql" / f"{name}.sql").read_text(), con)


def score_suppliers(s, weights=WEIGHTS):
    """Score 0-100. OTIF runs from 80% (0) to 98% (100); defects from 4% (0) to 0% (100)."""
    d = s.copy()
    d["otif_pts"] = ((d.otif - .80) / .18).clip(0, 1) * 100
    d["quality_pts"] = (1 - d.defect_rate / .04).clip(0, 1) * 100
    d["contract_pts"] = d.contract_share * 100
    d["audit_pts"] = (d.audit_status == "Valid") * 100.0
    d["score"] = sum(d[f"{k}_pts"] * w for k, w in weights.items())
    d["review"] = (d.score < 50) | ((d.audit_status == "Expired") & (d.category_share > .25))
    return d.sort_values("score").reset_index(drop=True)


def harmonisation(po):
    """Spend above the network median price for the same item, by item and site."""
    g = po.assign(spend=po.qty * po.unit_price).groupby(["item_id", "site"], as_index=False)[["qty", "spend"]].sum()
    g["price"] = g.spend / g.qty
    g["median_price"] = g.groupby("item_id").price.transform("median")
    g["gap"] = ((g.price - g.median_price) * g.qty).clip(lower=0)
    return g.sort_values("gap", ascending=False)
