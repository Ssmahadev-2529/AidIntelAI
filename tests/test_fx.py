"""Tests for Phase 7 root-cause enrichment and Phase 8 authentic multi-currency FX."""

from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_root_causes_include_multicountry_and_diagnostics() -> None:
    resp = client.get("/api/root-causes", params={"currency": "USD"})
    assert resp.status_code == 200
    body = resp.json()
    ids = {f["id"] for f in body["findings"]}
    assert {
        "unbudgeted_disbursements",
        "budget_revisions",
        "period_horizon_mismatch",
        "lifecycle_status",
        "schedule_delays",
        "transaction_reversals",
        "multicountry_dilution",
    }.issubset(ids)


def test_fx_rates_loaded_with_provenance() -> None:
    resp = client.get("/api/fx/rates", params={"currency": "EUR"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_rates"] > 20
    assert body["metadata"]["indicator"] == "PA.NUS.FCRF"
    assert all(r["currency"] == "EUR" and r["usd_per_unit"] > 0 for r in body["items"])


def test_fx_converted_summary_never_invents_missing_rates() -> None:
    resp = client.get("/api/fx/converted-summary", params={"year_start": 2015, "year_end": 2025})
    assert resp.status_code == 200
    body = resp.json()
    assert body["converted_usd_net_disbursement_subtotal"] > 75_000_000_000.0
    xdr = [c for c in body["currencies"] if c["currency"] == "XDR"]
    assert len(xdr) == 1
    assert xdr[0]["converted_disbursement_usd"] == 0.0
    assert xdr[0]["coverage_pct"] == 0.0
    unconv_ccys = {u["currency"] for u in body["unconverted_remainders"]}
    assert "XDR" in unconv_ccys

    # Verify FX endpoint honors donor/country entity filters
    filt = client.get("/api/fx/converted-summary", params={"year_start": 2015, "year_end": 2025, "donor": "World Bank"})
    assert filt.status_code == 200
    assert filt.json()["converted_usd_net_disbursement_subtotal"] < body["converted_usd_net_disbursement_subtotal"]
    assert filt.json()["converted_usd_net_disbursement_subtotal"] > 0
