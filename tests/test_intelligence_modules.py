"""Verification tests for Gold Medallion lineage, Explainable ML, RAG Assistant, Proposals, Impact, Geospatial & Search."""

from pathlib import Path
import json

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.services.data_store import get_data_store

BASE_DIR = Path(__file__).resolve().parent.parent


def test_gold_medallion_lineage_and_network_exist() -> None:
    lineage_path = BASE_DIR / "output" / "gold" / "medallion_lineage.json"
    assert lineage_path.exists(), "Gold medallion_lineage.json missing"
    lineage = json.loads(lineage_path.read_text(encoding="utf-8"))
    assert set(lineage.keys()) >= {"bronze", "silver", "gold"}
    assert lineage["gold"]["donor_recipient_network_edges"] > 0
    store = get_data_store()
    assert len(store.donor_recipient_network) > 0


def test_ml_explainability_endpoints() -> None:
    with TestClient(app) as client:
        fc = client.get("/api/ml/forecast", params={"currency": "USD"})
        assert fc.status_code == 200
        fc_data = fc.json()
        assert "feature_importance" in fc_data
        assert len(fc_data["feature_importance"]) > 0
        total_imp = sum(float(x["relative_share_pct"]) for x in fc_data["feature_importance"])
        assert 95.0 <= total_imp <= 105.0

        an = client.get("/api/ml/anomalies", params={"currency": "USD", "top_n": 5})
        assert an.status_code == 200
        an_data = an.json()
        assert len(an_data["anomalies"]) > 0
        assert "top_feature_drivers" in an_data["anomalies"][0]
        assert len(an_data["anomalies"][0]["top_feature_drivers"]) > 0


def test_rag_assistant_query_and_exports() -> None:
    with TestClient(app) as client:
        r = client.post(
            "/api/assistant/query",
            json={"query": "Central African Republic development need and USD funding gap"},
        )
        assert r.status_code == 200
        body = r.json()
        assert body["retrieval_mode"]
        assert len(body["verified_facts"]) >= 1
        assert len(body["sources_cited"]) >= 1
        assert len(body["limitations"]) >= 1

        md = client.get("/api/assistant/export", params={"query": "India disbursement and WDI trend", "format": "md"})
        assert md.status_code == 200
        assert "AIDINTEL" in md.text or "Verified" in md.text

        pdf = client.get("/api/assistant/export", params={"query": "India disbursement and WDI trend & <Phase 1>", "format": "pdf"})
        assert pdf.status_code == 200
        assert pdf.content.startswith(b"%PDF")

        # Regression checks for all donor & fallback RAG branches
        for q in (
            "Which donors contribute the most USD comparable disbursements and what is their utilization?",
            "World Bank utilization and disbursements",
            "zzzz nonexistent topic xyz",
        ):
            res = client.post("/api/assistant/query", json={"query": q})
            assert res.status_code == 200
            assert len(res.json()["verified_facts"]) >= 1


def test_proposal_impact_geospatial_and_search_endpoints() -> None:
    with TestClient(app) as client:
        pr = client.get(
            "/api/proposals/analyze",
            params={"country_code": "IN", "sector_domain": "Health & Reproductive Health", "target_budget_usd": 5000000},
        )
        assert pr.status_code == 200
        pr_data = pr.json()
        assert len(pr_data["recommended_donors"]) > 0
        assert pr_data["proposal_input"]["country_code"] == "IN"
        assert pr_data["country_need_context"]["need_index"] is not None

        pr_pdf = client.get("/api/proposals/export", params={"country_code": "IN", "format": "pdf"})
        assert pr_pdf.status_code == 200
        assert pr_pdf.content.startswith(b"%PDF")

        imp = client.get("/api/impact/monitoring", params={"country_code": "IN"})
        assert imp.status_code == 200
        imp_data = imp.json()
        assert imp_data["country"]["country_code"] == "IN"
        assert len(imp_data["wdi_outcome_deltas"]) > 0
        assert "non_causal_disclaimer" in imp_data

        geo = client.get("/api/geospatial/map-data", params={"currency": "USD", "sector_domain": "health"})
        assert geo.status_code == 200
        assert geo.json()["total"] > 0

        net = client.get("/api/network/stakeholders", params={"country_code": "IN", "limit": 5})
        assert net.status_code == 200
        assert net.json()["total_edges"] > 0

        srch = client.get("/api/search", params={"q": "India"})
        assert srch.status_code == 200
        srch_data = srch.json()
        assert len(srch_data["countries"]) >= 1

        sp = client.get("/api/spark/performance")
        assert sp.status_code == 200
        sp_data = sp.json()
        assert len(sp_data["benchmarks"]) == 18
        assert sp_data["storage_footprint_bytes"]["parquet_compression_ratio_budgets"] > 100

        sub = client.get("/api/geospatial/subnational")
        assert sub.status_code == 200
        sub_data = sub.json()
        assert sub_data["summary"]["geocoded_activities"] == 2386
        assert len(sub_data["flow_separation"]) >= 30
        assert len(sub_data["clusters"]) > 0

        rc = client.get("/api/root-causes", params={"currency": "USD"})
        assert rc.status_code == 200
        assert len(rc.json()["findings"]) >= 10
        assert rc.json()["findings"][0]["relevant_dataset"]
