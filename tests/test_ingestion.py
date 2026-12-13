"""Tests for Phase 10 non-destructive automated IATI ingestion & change detection."""

import io
import secrets
import shutil

import pandas as pd
from fastapi.testclient import TestClient

from backend.app.core.config import settings
from backend.app.core.database import init_db
from backend.app.main import app
from backend.app.services.data_store import get_data_store


def test_incremental_ingestion_diff_and_quarantine(monkeypatch) -> None:
    init_db()
    secret = secrets.token_urlsafe(16)
    monkeypatch.setattr(settings, "bootstrap_admin_secret", secret)

    with TestClient(app) as client:
        uname = f"analyst_{secrets.token_hex(4)}"
        reg = client.post(
            "/api/auth/register",
            json={
                "username": uname,
                "email": f"{uname}@example.org",
                "password": secrets.token_urlsafe(12),
                "requested_role": "analyst",
            },
            headers={"X-Bootstrap-Secret": secret},
        )
        assert reg.status_code == 201
        token = reg.json()["access_token"]

        store = get_data_store()
        sample = store.clean_activity[["iati_identifier", "title_narrative", "reporting_org_ref"]].head(3).copy()

        # Row 0: unchanged; Row 1: modified title; Row 2: newly added identifier; Row 3: invalid missing ID
        sample.iloc[1, sample.columns.get_loc("title_narrative")] = str(sample.iloc[1]["title_narrative"]) + " [UPDATED]"
        sample.iloc[2, sample.columns.get_loc("iati_identifier")] = "TEST-INC-NEW-001"
        bad_row = pd.DataFrame([{"iati_identifier": "", "title_narrative": "No ID row", "reporting_org_ref": "ORG-1"}])
        batch = pd.concat([sample, bad_row], ignore_index=True)

        buf = io.BytesIO(batch.to_csv(index=False).encode("utf-8"))
        resp = client.post(
            "/api/ingestion/stage-csv",
            data={"dataset_type": "activity"},
            files={"file": ("incremental_test.csv", buf, "text/csv")},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        body = resp.json()
        try:
            assert body["original_csvs_untouched"] is True
            assert body["incoming_rows"] == 4
            assert body["valid_rows"] == 3
            assert body["rejected_rows"] == 1
            assert body["unchanged_identifiers"] == 1
            assert body["modified_identifiers"] == 1
            assert body["added_identifiers"] == 1

            hist = client.get("/api/ingestion/history")
            assert hist.status_code == 200
            assert any(r["run_id"] == body["run_id"] for r in hist.json()["runs"])
        finally:
            snap_dir = settings.base_dir / "ingestion_snapshots" / body["run_id"]
            if snap_dir.exists():
                shutil.rmtree(snap_dir, ignore_errors=True)
