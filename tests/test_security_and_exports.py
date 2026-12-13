"""Tests for Phase 11 RBAC authentication, password hashing, and CSV/Excel/PDF exports."""

import io
import secrets

import openpyxl
from fastapi.testclient import TestClient

from backend.app.core.config import settings
from backend.app.core.database import init_db
from backend.app.main import app


def test_rbac_auth_lifecycle_and_enforcement(monkeypatch) -> None:
    init_db()
    boot = secrets.token_urlsafe(16)
    monkeypatch.setattr(settings, "bootstrap_admin_secret", boot)

    with TestClient(app) as client:
        # 1. Unauthenticated /me fails 401
        assert client.get("/api/auth/me").status_code == 401

        # 2. Register normal viewer (no secret)
        v_user = f"viewer_{secrets.token_hex(4)}"
        v_pass = secrets.token_urlsafe(12)
        r_view = client.post(
            "/api/auth/register",
            json={"username": v_user, "email": f"{v_user}@example.org", "password": v_pass},
        )
        assert r_view.status_code == 201
        v_token = r_view.json()["access_token"]
        assert r_view.json()["user"]["role"] == "viewer"

        # 3. Privilege self-escalation rejected 403 without secret
        r_bad = client.post(
            "/api/auth/register",
            json={
                "username": f"bad_{secrets.token_hex(4)}",
                "email": f"bad_{secrets.token_hex(4)}@example.org",
                "password": secrets.token_urlsafe(12),
                "requested_role": "admin",
            },
        )
        assert r_bad.status_code == 403

        # 4. Viewer cannot upload incremental CSV (403 Forbidden)
        r_forbid = client.post(
            "/api/ingestion/stage-csv",
            data={"dataset_type": "activity"},
            files={"file": ("x.csv", io.BytesIO(b"iati_identifier\nX\n"), "text/csv")},
            headers={"Authorization": f"Bearer {v_token}"},
        )
        assert r_forbid.status_code == 403

        # 5. Bootstrap admin -> login -> verify /me -> promote viewer to analyst -> verify audit log
        a_user = f"admin_{secrets.token_hex(4)}"
        a_pass = secrets.token_urlsafe(12)
        r_adm = client.post(
            "/api/auth/register",
            json={
                "username": a_user,
                "email": f"{a_user}@example.org",
                "password": a_pass,
                "requested_role": "admin",
            },
            headers={"X-Bootstrap-Secret": boot},
        )
        assert r_adm.status_code == 201

        r_login = client.post("/api/auth/login", json={"username": a_user, "password": a_pass})
        assert r_login.status_code == 200
        a_token = r_login.json()["access_token"]

        assert client.post("/api/auth/login", json={"username": a_user, "password": "wrong"}).status_code == 401
        assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {a_token}"}).json()["role"] == "admin"

        r_prom = client.patch(
            f"/api/auth/users/{v_user}/role",
            json={"role": "analyst"},
            headers={"Authorization": f"Bearer {a_token}"},
        )
        assert r_prom.status_code == 200
        assert r_prom.json()["role"] == "analyst"

        r_logs = client.get("/api/auth/audit-logs", headers={"Authorization": f"Bearer {a_token}"})
        assert r_logs.status_code == 200
        assert len(r_logs.json()["items"]) >= 3


def test_all_six_report_exports_csv_xlsx_pdf() -> None:
    with TestClient(app) as client:
        cat = client.get("/api/reports/catalog")
        assert cat.status_code == 200
        report_ids = [r["id"] for r in cat.json()["reports"]]
        assert set(report_ids) == {"countries", "donors", "sectors", "utilization", "root-causes", "data-quality"}

        for rtype in report_ids:
            r_csv = client.get(f"/api/reports/export/{rtype}", params={"format": "csv", "currency": "USD"})
            assert r_csv.status_code == 200
            assert "text/csv" in r_csv.headers["content-type"]
            assert len(r_csv.content) > 40

            r_xlsx = client.get(f"/api/reports/export/{rtype}", params={"format": "xlsx", "currency": "USD"})
            assert r_xlsx.status_code == 200
            wb = openpyxl.load_workbook(io.BytesIO(r_xlsx.content))
            assert "Report Data" in wb.sheetnames and "Metadata" in wb.sheetnames

            r_pdf = client.get(f"/api/reports/export/{rtype}", params={"format": "pdf", "currency": "USD"})
            assert r_pdf.status_code == 200
            assert r_pdf.content[:4] == b"%PDF"
