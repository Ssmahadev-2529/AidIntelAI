"""Self-contained Playwright E2E tests verifying the full React + FastAPI AIDINTEL stack."""

import os
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parent.parent


def _wait_port(host: str, port: int, timeout: float = 30.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=1.0):
                return
        except OSError:
            time.sleep(0.3)
    raise TimeoutError(f"Server did not open {host}:{port} within {timeout}s")


@pytest.fixture(scope="module")
def live_frontend_url():
    ui_port = 15173
    full_env = {**os.environ, "PYTHONPATH": str(BASE_DIR)}
    uvicorn_exe = str(Path(sys.executable).parent / "uvicorn.exe")
    api_proc = subprocess.Popen(
        [uvicorn_exe, "backend.app.main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=str(BASE_DIR),
        env=full_env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    _wait_port("127.0.0.1", 8000, timeout=30.0)

    npm_cmd = "npm.cmd" if sys.platform == "win32" else "npm"
    ui_proc = subprocess.Popen(
        [npm_cmd, "run", "preview", "--", "--host", "127.0.0.1", "--port", str(ui_port)],
        cwd=str(BASE_DIR / "frontend"),
        env=full_env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        _wait_port("127.0.0.1", ui_port, timeout=30.0)
        yield f"http://127.0.0.1:{ui_port}"
    finally:
        ui_proc.terminate()
        api_proc.terminate()
        try:
            ui_proc.wait(timeout=8)
        except Exception:
            ui_proc.kill()
        try:
            api_proc.wait(timeout=8)
        except Exception:
            api_proc.kill()


def test_e2e_all_twelve_pages_and_flows(live_frontend_url: str) -> None:
    console_errors = []
    http_errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel="msedge")
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.on("pageerror", lambda err: console_errors.append(str(err)))
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on(
            "response",
            lambda res: http_errors.append(f"{res.status} {res.url}")
            if ("127.0.0.1" in res.url and res.status >= 400)
            else None,
        )

        page.goto(live_frontend_url)
        page.get_by_text("USD 30.42B").first.wait_for(timeout=15000)

        # Toggle Historical FX View on Overview
        page.get_by_role("button", name="USD Historical FX View").click()
        page.get_by_text("Converted USD Subtotals").first.wait_for(timeout=10000)

        # Switch Currency -> EUR & back -> USD
        page.get_by_label("Currency filter").select_option("EUR")
        page.get_by_text("EUR 10.15B").first.wait_for(timeout=10000)
        page.get_by_label("Currency filter").select_option("USD")
        page.get_by_text("USD 30.42B").first.wait_for(timeout=10000)

        # Navigate across all remaining 11 pages
        nav_checks = [
            ("Global Funding Map", "105 recipient countries"),
            ("Country Intelligence", "Single-Country vs. Multi-Country"),
            ("Sector Intelligence", "Top DAC Sectors"),
            ("Donor Intelligence", "Top Reporting Organizations"),
            ("Budget vs Disbursement", "Activity Budget Records"),
            ("Funding Gap Investigation", "Comparable Net Gap"),
            ("Root-Cause Explorer", "Multi-Country Allocation Dilution"),
            ("Predictive Intelligence", "HistGradientBoostingRegressor"),
            ("Data Quality & Transparency", "Cleaning & Quarantine Summary"),
            ("Activity Explorer", "44000-P102771"),
            ("Reports & Downloads", "Country Funding Report"),
            ("Development Need Overview", "Mean Development Need Index"),
            ("Poverty & Aid Analysis", "Poverty Headcount (%) vs. log1p(Aid per Capita USD)"),
            ("Healthcare & Aid Analysis", "Health-Sector FX Disbursed"),
            ("Country Need vs Aid", "Configurable Indicator Weights"),
            ("Sector Mismatch Analysis", "Sector Domain Need vs. Allocation Summary"),
            ("Global Mismatch Map", "Donor Concentration"),
            ("Statistical Analysis", "Formal Hypothesis Tests"),
            ("Evidence Recommendations", "Decision Intelligence Standard"),
            ("AI Research Assistant", "Grounded AI Research Assistant"),
            ("Proposal Intelligence", "Draft Logical Framework"),
            ("Impact Monitoring", "Cumulative Aid Disbursement vs. Annual Flow"),
            ("Spark Performance Lab", "Parquet Compression (Budgets)"),
        ]
        for nav_name, expected_text in nav_checks:
            page.get_by_role("button", name=nav_name).click()
            page.get_by_text(expected_text).first.wait_for(timeout=15000)
            if nav_name == "Global Funding Map":
                # Zero-key Leaflet renders immediately with donor, sector & gap drill-downs; no Google key prompt
                assert page.get_by_text("Configure Google Maps Platform").count() == 0
                page.get_by_text("Donor Funding Contributions").first.wait_for(timeout=5000)
                page.get_by_text("Sector Distribution").first.wait_for(timeout=5000)
                page.get_by_text("Comparable Funding Gap").first.wait_for(timeout=5000)
                page.get_by_text("Donor-to-Recipient Stakeholder Flows").first.wait_for(timeout=10000)
                page.get_by_text("Subnational Geocoded Project Hotspots").first.wait_for(timeout=10000)
                page.get_by_role("button", name="OpenStreetMap").click()
                page.get_by_role("button", name="CARTO Vector-Style").click()
                page.get_by_role("button", name="IN", exact=True).click()
                page.get_by_text("Drilled down to country:").first.wait_for(timeout=5000)
                page.get_by_role("button", name="Clear selection").click()
            elif nav_name == "Sector Intelligence":
                page.get_by_text("Comparable Sector Funding Gaps").first.wait_for(timeout=5000)
            elif nav_name == "Predictive Intelligence":
                page.get_by_text("Permutation Feature Importance").first.wait_for(timeout=10000)
            elif nav_name == "AI Research Assistant":
                page.get_by_role("button", name="Query Evidence").click()
                page.get_by_text("Verified Data Findings").first.wait_for(timeout=10000)

        # Verify Unified Global Search in header
        gs = page.get_by_label("Unified global search")
        gs.fill("India")
        page.get_by_label("Global search results").wait_for(timeout=10000)
        page.get_by_label("Clear global search").click()

        # Verify Sign In modal viewer registration flow
        page.get_by_role("button", name="Sign In").click()
        page.get_by_role("button", name="Need an account? Register as viewer").click()
        u = f"pw_{secrets.token_hex(4)}"
        page.get_by_placeholder("Username").fill(u)
        page.get_by_placeholder("Email").fill(f"{u}@example.org")
        page.get_by_placeholder("Password (min 8 chars)").fill(secrets.token_urlsafe(12))
        page.get_by_role("button", name="Register").click()
        page.get_by_text(f"{u} (viewer)").first.wait_for(timeout=10000)

        # Toggle dark mode
        page.get_by_label("Toggle dark mode").click()
        assert "dark" in (page.evaluate("document.documentElement.className") or "")

        # Verify horizontal top navigation bar & desktop sidebar collapse toggle
        top_nav = page.get_by_label("Top navigation bar")
        top_nav.get_by_role("link", name="Executive Overview").click()
        page.get_by_text("USD 30.42B").first.wait_for(timeout=10000)
        page.get_by_role("button", name="Open navigation").click()
        assert page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth") <= 0

        browser.close()

    assert console_errors == [], f"Unexpected browser console/page errors: {console_errors}"
    assert http_errors == [], f"Unexpected local HTTP >=400 responses: {http_errors}"
