"""Tests for Phase 9 Machine Learning anomaly detection and chronological forecasting."""

from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_ml_anomaly_detection_usd() -> None:
    resp = client.get("/api/ml/anomalies", params={"currency": "USD", "top_n": 15})
    assert resp.status_code == 200
    body = resp.json()
    assert body["currency"] == "USD"
    assert body["total_evaluated"] >= 5000
    assert body["flagged_count"] > 0
    assert len(body["anomalies"]) == 15
    assert len(body["unusual_donors"]) > 0
    assert "never imply fraud" in body["disclaimer"].lower()


def test_ml_forecast_chronological_split_and_baseline() -> None:
    resp = client.get("/api/ml/forecast", params={"currency": "USD", "horizon_years": 3})
    assert resp.status_code == 200
    body = resp.json()
    assert body["is_estimate"] is True
    assert "ESTIMATE" in body["label"]
    assert len(body["evaluation"]) == 4
    models = {e["model"] for e in body["evaluation"]}
    assert any("Zero Disbursement" in m for m in models)
    assert any("Naive Persistence Baseline" in m for m in models)
    assert any("HistGradientBoostingRegressor" in m for m in models)
    # Full unbiased panel retains >= 3000 transitions in 2023-2025 USD holdout
    assert body["evaluation"][0]["n"] >= 3000
    assert len(body["forecasts"]) == 3
    for f in body["forecasts"]:
        assert f["ci_90_lower"] <= f["predicted_disbursement"] <= f["ci_90_upper"]


def test_ml_forecast_sparse_currency_fallback() -> None:
    resp = client.get("/api/ml/forecast", params={"currency": "NGN", "horizon_years": 2})
    assert resp.status_code == 200
    body = resp.json()
    assert body["is_estimate"] is True
    assert "Baseline" in body["selected_model"]
