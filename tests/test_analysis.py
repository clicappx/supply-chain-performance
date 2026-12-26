import pandas as pd
import pytest

from src import analysis, generate_data


@pytest.fixture(scope="module")
def frames():
    return generate_data.generate(3000)


def test_price_and_volume_effects_explain_the_whole_variance(frames):
    v = analysis.query(analysis.load_database(frames), "budget_variance")
    assert (v.price_effect + v.volume_effect).sum() == pytest.approx((v.actual - v.budget).sum())


def test_no_spend_is_lost_in_the_joins(frames):
    po, con = frames["purchase_orders"], analysis.load_database(frames)
    total = (po.qty * po.unit_price).sum()
    for q, col in (("budget_variance", "actual"), ("supplier_performance", "spend"), ("emissions", "spend")):
        assert analysis.query(con, q)[col].sum() == pytest.approx(total)


def test_perfect_supplier_scores_100():
    s = pd.DataFrame({"otif": [1.0], "defect_rate": [0.0], "contract_share": [1.0], "audit_status": ["Valid"],
                      "category_share": [.1]})
    assert analysis.score_suppliers(s).score[0] == pytest.approx(100)


def test_harmonisation_counts_only_prices_above_median():
    po = pd.DataFrame({"item_id": ["x"] * 3, "site": ["a", "b", "c"], "qty": [10] * 3, "unit_price": [1.0, 2.0, 3.0]})
    assert analysis.harmonisation(po).gap.sum() == pytest.approx(10)
