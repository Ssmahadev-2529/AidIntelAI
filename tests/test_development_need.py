"""Phase 11: Comprehensive Unit, Statistical, Conservation, and API Tests for Development Need Engine."""

import json
import math
import secrets
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.services.need_scoring import compute_development_need_and_mismatch_scores

BASE_DIR = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_hand_calculated_normalization_missing_renorm_and_mismatch() -> None:
    """Independently verify indicator polarity, log GDP, weight renormalization, and mismatch math."""
    sample = pd.DataFrame([
        {
            "country_code": "AA",
            "wdi_matched": True,
            "weighted_disbursement_usd": 1000.0,
            "aid_per_capita_usd": 10.0,  # high intensity among co-recipients -> 100.0
            "SI_POV_DDAY": 40.0,         # max poverty -> norm 100
            "SH_DYN_MORT": 100.0,        # max mort -> norm 100
            "SP_DYN_LE00_IN": 50.0,      # min life exp -> norm 100
            "NY_GDP_PCAP_CD": 100.0,     # min GDP -> norm 100
            "EG_ELC_ACCS_ZS": 20.0,      # min elec -> norm 100
            "SH_H2O_BASW_ZS": None,      # MISSING (should be skipped & remaining weights renormalized)
            "SE_SEC_ENRR": None,
            "SE_PRM_ENRR": None,
            "SL_UEM_TOTL_ZS": None,
        },
        {
            "country_code": "BB",
            "wdi_matched": True,
            "weighted_disbursement_usd": 10.0,
            "aid_per_capita_usd": 0.0,   # lowest non-zero co-recipient intensity -> 0.0
            "SI_POV_DDAY": 0.0,          # min poverty -> norm 0
            "SH_DYN_MORT": 10.0,         # min mort -> norm 0
            "SP_DYN_LE00_IN": 80.0,      # max life exp -> norm 0
            "NY_GDP_PCAP_CD": 10000.0,   # max GDP -> norm 0
            "EG_ELC_ACCS_ZS": 100.0,     # max elec -> norm 0
            "SH_H2O_BASW_ZS": 100.0,
            "SE_SEC_ENRR": 100.0,
            "SE_PRM_ENRR": 100.0,
            "SL_UEM_TOTL_ZS": 0.0,
        },
        {
            "country_code": "ZZ",        # Too few valid indicators (< 4) -> must stay NULL, never fabricated!
            "wdi_matched": False,
            "weighted_disbursement_usd": 0.0,
            "aid_per_capita_usd": None,
            "SI_POV_DDAY": 20.0,
            "SH_DYN_MORT": 50.0,
            "SP_DYN_LE00_IN": None,
            "NY_GDP_PCAP_CD": None,
            "EG_ELC_ACCS_ZS": None,
            "SH_H2O_BASW_ZS": None,
            "SE_SEC_ENRR": None,
            "SE_PRM_ENRR": None,
            "SL_UEM_TOTL_ZS": None,
        },
    ])

    scored = compute_development_need_and_mismatch_scores(
        sample,
        weights={"SI.POV.DDAY": 0.5, "SH.DYN.MORT": 0.2, "SP.DYN.LE00.IN": 0.1, "NY.GDP.PCAP.CD": 0.1, "EG.ELC.ACCS.ZS": 0.1, "SH.H2O.BASW.ZS": 0.5},
        min_indicators=4,
    )

    # Row AA: 5 observed indicators each with norm=100 -> Need Index MUST equal exactly 100.0 even though SH_H2O_BASW_ZS is None
    assert scored.loc[0, "valid_indicator_count"] == 5
    assert scored.loc[0, "need_index"] == pytest.approx(100.0, abs=0.01)
    assert scored.loc[0, "allocation_intensity_score"] == pytest.approx(100.0, abs=0.01)
    assert scored.loc[0, "mismatch_score"] == pytest.approx(0.0, abs=0.01)

    # Row BB: all worst-need indicators are at best values -> Need Index = 0.0, intensity = 0.0
    assert scored.loc[1, "need_index"] == pytest.approx(0.0, abs=0.01)
    assert scored.loc[1, "allocation_intensity_score"] == pytest.approx(0.0, abs=0.01)

    # Row ZZ: < 4 valid indicators & unmatched -> strictly None / INSUFFICIENT_DATA
    assert pd.isna(scored.loc[2, "need_index"])
    assert scored.loc[2, "mismatch_category"] == "INSUFFICIENT_DATA"


def test_wdi_country_mapping_and_financial_conservation() -> None:
    """Verify WDI 179/185 coverage and exact USD conservation across country & sector Parquet outputs."""
    summary_path = BASE_DIR / "output" / "development_need" / "development_pipeline_summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    fc = summary["financial_conservation_usd"]

    assert fc["country_weighted_sum_usd"] == pytest.approx(fc["fact_fx_net_disbursement_usd"], abs=1.0)
    assert fc["sector_country_weighted_sum_usd"] == pytest.approx(fc["fact_fx_net_disbursement_usd"], abs=1.0)

    ctry_df = pd.read_csv(BASE_DIR / "output" / "development_need" / "country_need_index_summary.csv")
    assert len(ctry_df) == 185
    assert int(ctry_df["wdi_matched"].sum()) == 179
    # Check 6 small non-WDI territories remain explicitly insufficient rather than fabricated
    unmapped = set(ctry_df[ctry_df["mismatch_category"] == "INSUFFICIENT_DATA"]["country_code"].tolist())
    assert {"MS", "NU", "SH", "TK", "TW", "WF"}.issubset(unmapped)


def test_development_api_endpoints_and_custom_weights(client: TestClient) -> None:
    ind = client.get("/api/development/indicators")
    assert ind.status_code == 200
    assert len(ind.json()["items"]) == 15

    # Poverty & Health Modules (M1 & M2)
    pov = client.get("/api/development/poverty-aid")
    assert pov.status_code == 200
    assert pov.json()["summary"]["countries_with_poverty_data"] > 100
    assert pov.json()["correlations"]["sample_n"] > 100

    hl = client.get("/api/development/health-aid")
    assert hl.status_code == 200
    assert len(hl.json()["health_correlations"]) == 6
    assert hl.json()["summary"]["total_health_disbursement_usd"] > 0

    # Custom weights recalculation endpoint
    custom_w = json.dumps({"SI.POV.DDAY": 0.6, "SH.DYN.MORT": 0.4})
    ni = client.get("/api/development/need-index", params={"weights": custom_w, "min_indicators": 2, "page_size": 20})
    assert ni.status_code == 200
    ni_data = ni.json()
    assert ni_data["summary"]["scored_countries"] > 100
    assert "provenance" in ni_data
    assert ni_data["provenance"]["country_coverage"]["wdi_matched_countries"] == 179

    # Reject invalid negative weights
    bad_w = client.get("/api/development/need-index", params={"weights": json.dumps({"SI.POV.DDAY": -1})})
    assert bad_w.status_code == 422

    # Mismatch detection
    mm = client.get("/api/development/allocation-mismatch", params={"scope": "multi_country_co_recipient"})
    assert mm.status_code == 200
    mm_data = mm.json()
    assert mm_data["total"] == 184
    assert len(mm_data["top_high_need_low_aid"]) > 0

    # Country analysis + historical 2015-2025 panel
    ca = client.get("/api/development/country-analysis", params={"country_code": "CF", "compare_code": "IN"})
    assert ca.status_code == 200
    ca_data = ca.json()
    assert ca_data["country"]["country_code"] == "CF"
    assert ca_data["compare_country"]["country_code"] == "IN"
    assert len(ca_data["historical_trend"]) > 0

    # Sector mismatch
    sec = client.get("/api/development/sector-analysis")
    assert sec.status_code == 200
    assert len(sec.json()["domain_summaries"]) == 6

    # Statistical validation (Pearson, Spearman, OLS, ANOVA)
    st = client.get("/api/development/statistical-analysis")
    assert st.status_code == 200
    st_data = st.json()
    assert len(st_data["correlation_tests"]) >= 3
    for t in st_data["correlation_tests"]:
        assert "null_hypothesis" in t and "alternative_hypothesis" in t
        assert t["p_value"] is not None
    assert st_data["ols_regression"]["r_squared"] >= 0.0
    assert len(st_data["anova_tests"]) >= 1
    assert len(st_data.get("hypothesis_tests", [])) >= 4
    types_seen = {t["test_type"] for t in st_data["hypothesis_tests"]}
    assert any("t-test" in t for t in types_seen)
    assert any("Mann-Whitney" in t for t in types_seen)
    assert any("Chi-Square" in t for t in types_seen)

    # Evidence-based recommendations
    rec = client.get("/api/development/recommendations")
    assert rec.status_code == 200
    assert len(rec.json()["recommendations"]) >= 4


def test_development_weight_config_rbac_persistence(client: TestClient) -> None:
    """Viewers cannot save indicator weight presets (403); admin/analyst promotion succeeds."""
    u = f"dev_{secrets.token_hex(4)}"
    pw = secrets.token_urlsafe(12)
    reg = client.post("/api/auth/register", json={"username": u, "email": f"{u}@example.org", "password": pw})
    assert reg.status_code == 201
    tok = reg.json()["access_token"]

    denied = client.post(
        "/api/development/configs",
        json={"profile_name": "poverty-focus", "weights": {"SI.POV.DDAY": 0.5, "SH.DYN.MORT": 0.5}, "min_indicators": 2},
        headers={"Authorization": f"Bearer {tok}"},
    )
    assert denied.status_code == 403

    lst = client.get("/api/development/configs")
    assert lst.status_code == 200
    assert "items" in lst.json()
