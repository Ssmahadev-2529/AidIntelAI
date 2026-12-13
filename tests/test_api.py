"""Phase 3: Comprehensive FastAPI tests verifying every endpoint against verified CSV/Parquet outputs."""

from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

BASE_DIR = Path(r"D:\Myprojects\BDA495")


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health_and_openapi(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["spark_rerun_required"] is False
    assert "USD" in data["available_currencies"]
    assert len(data["available_currencies"]) == 16

    docs = client.get("/openapi.json")
    assert docs.status_code == 200
    assert "/api/overview" in docs.json()["paths"]


def test_currencies_match_verified_outputs(client):
    r = client.get("/api/currencies")
    assert r.status_code == 200
    items = {row["currency"]: row for row in r.json()}

    util_csv = pd.read_csv(BASE_DIR / "output" / "utilization" / "utilization_overall_by_currency.csv")
    for _, row in util_csv.iterrows():
        ccy = row["currency"]
        assert ccy in items
        assert items[ccy]["comparable_activities"] == int(row["comparable_activities"])
        assert items[ccy]["comparable_budget_2015_2026"] == pytest.approx(float(row["comparable_budget_2015_2026"]), abs=0.05)
        assert items[ccy]["comparable_disbursement_2015_2026"] == pytest.approx(float(row["comparable_disbursement_2015_2026"]), abs=0.05)
        assert items[ccy]["comparable_funding_gap"] == pytest.approx(float(row["comparable_funding_gap"]), abs=0.05)


@pytest.mark.parametrize("ccy", ["USD", "EUR", "GBP", "CAD", "INR"])
def test_overview_matches_utilization_csv(client, ccy):
    r = client.get("/api/overview", params={"currency": ccy, "year_start": 2015, "year_end": 2026})
    assert r.status_code == 200
    data = r.json()

    util_csv = pd.read_csv(BASE_DIR / "output" / "utilization" / "utilization_overall_by_currency.csv")
    expected = util_csv[util_csv["currency"] == ccy].iloc[0]

    assert data["comparable_activities"] == int(expected["comparable_activities"])
    assert data["comparable_budget"] == pytest.approx(float(expected["comparable_budget_2015_2026"]), abs=0.05)
    assert data["comparable_disbursement"] == pytest.approx(float(expected["comparable_disbursement_2015_2026"]), abs=0.05)
    assert data["comparable_funding_gap"] == pytest.approx(float(expected["comparable_funding_gap"]), abs=0.05)
    assert data["comparable_utilization_pct"] == pytest.approx(float(expected["comparable_utilization_pct"]), abs=0.02)
    assert data["unbudgeted_disbursement"] == pytest.approx(float(expected["unbudgeted_disbursement_2015_2026"]), abs=0.05)


def test_overview_pre2015_comparability_guard(client):
    r = client.get("/api/overview", params={"currency": "USD", "year_start": 2008, "year_end": 2026})
    assert r.status_code == 200
    data = r.json()
    assert data["comparable_window_used"] == "2015-2026"
    # Selected effective budget expands to include 2008-2014, while comparable budget remains 2015-2026
    assert data["effective_budget_selected"] > data["comparable_budget"]
    assert data["comparable_budget"] == pytest.approx(30415586111.78, abs=1.0)


def test_countries_and_weight_conservation(client):
    r = client.get("/api/countries", params={"currency": "USD", "year_start": 1990, "year_end": 2055, "page_size": 200})
    assert r.status_code == 200
    data = r.json()
    b_ctry = pd.read_csv(BASE_DIR / "output" / "budget" / "budget_by_country.csv")
    t_ctry = pd.read_csv(BASE_DIR / "output" / "transactions" / "tx_by_country.csv")
    expected_usd_countries = set(b_ctry[b_ctry["currency"] == "USD"]["country_code"]) | set(
        t_ctry[t_ctry["currency"] == "USD"]["country_code"]
    )
    assert data["total"] == len(expected_usd_countries)  # 105 USD countries (185 across all 16 currencies)
    bud_ccy = pd.read_csv(BASE_DIR / "output" / "budget" / "budget_by_currency.csv")
    usd_bud = float(bud_ccy[bud_ccy["currency"] == "USD"].iloc[0]["total_effective_budget"])
    sum_ctry_bud = sum(item["weighted_budget"] for item in data["items"])
    assert sum_ctry_bud == pytest.approx(usd_bud, abs=5.0)


def test_sectors_and_weight_conservation(client):
    r = client.get("/api/sectors", params={"currency": "USD", "year_start": 1990, "year_end": 2055, "page_size": 200})
    assert r.status_code == 200
    payload = r.json()
    # Check page 1 + remaining pages sum to total USD budget
    items = payload["items"]
    for p in range(2, payload["total_pages"] + 1):
        items.extend(
            client.get(
                "/api/sectors",
                params={"currency": "USD", "year_start": 1990, "year_end": 2055, "page": p, "page_size": 200},
            ).json()["items"]
        )
    bud_ccy = pd.read_csv(BASE_DIR / "output" / "budget" / "budget_by_currency.csv")
    usd_bud = float(bud_ccy[bud_ccy["currency"] == "USD"].iloc[0]["total_effective_budget"])
    assert sum(x["weighted_budget"] for x in items) == pytest.approx(usd_bud, abs=5.0)

    # Verify comparable sector gap conservation and sector filtering
    sec_filtered = client.get("/api/sectors", params={"currency": "USD", "sector": "Solar", "page_size": 50})
    assert sec_filtered.status_code == 200
    assert sec_filtered.json()["total"] >= 1
    assert "comparable_funding_gap" in sec_filtered.json()["items"][0]


def test_donors_budgets_disbursements_and_gaps(client):
    don = client.get("/api/donors", params={"currency": "USD", "page_size": 10}).json()
    assert don["items"][0]["reporting_org_name"] == "World Bank"
    assert don["items"][1]["reporting_org_name"] == "Asian Development Bank"
    assert don["items"][1]["effective_budget"] == 0.0
    assert don["items"][1]["net_disbursement"] == pytest.approx(30812305711.44, abs=1.0)

    bud = client.get("/api/budgets", params={"currency": "USD", "page_size": 10})
    assert bud.status_code == 200
    assert bud.json()["total"] > 0

    tx = client.get("/api/disbursements", params={"currency": "USD", "page_size": 10})
    assert tx.status_code == 200
    assert tx.json()["total"] > 0

    gaps = client.get("/api/funding-gaps", params={"currency": "USD", "sort_by": "positive_gap", "page_size": 10})
    assert gaps.status_code == 200
    g_data = gaps.json()
    assert g_data["total_comparable"] == 1763
    assert len(g_data["unusual_patterns"]) > 0


def test_yearly_trends_root_causes_and_data_quality(client):
    yr = client.get("/api/yearly-trends", params={"currency": "USD", "year_start": 2015, "year_end": 2026})
    assert yr.status_code == 200
    years = [row["year"] for row in yr.json()]
    assert years == list(range(2015, 2027))

    rc = client.get("/api/root-causes", params={"currency": "USD"})
    assert rc.status_code == 200
    rc_data = rc.json()
    assert len(rc_data["findings"]) >= 5
    unbud_finding = [f for f in rc_data["findings"] if f["id"] == "unbudgeted_disbursements"][0]
    assert unbud_finding["relevant_amount"] == pytest.approx(39023456674.39, abs=1.0)

    dq = client.get("/api/data-quality")
    assert dq.status_code == 200
    assert dq.json()["reconciliation_summary"]["reconciliation_passed"] is True


def test_activities_and_slash_identifier_drilldown(client):
    lst = client.get("/api/activities", params={"currency": "USD", "search": "Karnataka", "page_size": 10})
    assert lst.status_code == 200
    assert lst.json()["total"] >= 1

    # Standard hyphen ID
    d1 = client.get("/api/activities/44000-P071160")
    assert d1.status_code == 200
    assert d1.json()["activity"]["iati_identifier"] == "44000-P071160"
    assert d1.json()["budget_lines_total"] > 0
    assert d1.json()["transaction_lines_total"] > 0

    # IATI ID containing slashes (UNICEF)
    d2 = client.get("/api/activities/XM-DAC-41122-India-2040/A0/06/100/102")
    assert d2.status_code == 200
    assert d2.json()["activity"]["iati_identifier"] == "XM-DAC-41122-India-2040/A0/06/100/102"


def test_validation_and_error_handling(client):
    assert client.get("/api/overview", params={"currency": "INVALID_CCY"}).status_code == 422
    assert client.get("/api/overview", params={"year_start": 2025, "year_end": 2020}).status_code == 422
    assert client.get("/api/activities/DOES-NOT-EXIST-999").status_code == 404
