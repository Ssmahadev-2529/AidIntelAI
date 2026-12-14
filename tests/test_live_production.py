"""Live production Playwright verification suite (enabled via AIDINTEL_LIVE_URL env var)."""

import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List

import pytest
from playwright.sync_api import sync_playwright

LIVE_URL = os.environ.get("AIDINTEL_LIVE_URL", "").strip().rstrip("/")
BASE_DIR = Path(__file__).resolve().parent.parent
AUDIT_DIR = BASE_DIR / "reports" / "live_audit"


@pytest.mark.skipif(not LIVE_URL, reason="Set AIDINTEL_LIVE_URL (e.g. https://aidintel-ai.vercel.app) to run live E2E")
def test_live_production_end_to_end() -> None:
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    trace_path = AUDIT_DIR / "live_trace.zip"
    report_path = AUDIT_DIR / "live_production_results.json"

    console_errors: List[str] = []
    page_errors: List[str] = []
    request_failures: List[str] = []
    http_errors: List[str] = []
    api_calls: List[Dict[str, Any]] = []
    page_results: List[Dict[str, Any]] = []

    started_at = time.time()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel="msedge")
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        context.tracing.start(screenshots=True, snapshots=True, sources=False)
        page = context.new_page()

        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("requestfailed", lambda req: request_failures.append(f"{req.method} {req.url}: {req.failure}"))
        page.on(
            "response",
            lambda res: (
                api_calls.append({"status": res.status, "url": res.url})
                if "aidintel-backend.onrender.com" in res.url
                else None,
                http_errors.append(f"{res.status} {res.url}")
                if (
                    ("aidintel-ai.vercel.app" in res.url or "aidintel-backend.onrender.com" in res.url)
                    and res.status >= 400
                )
                else None,
            ),
        )

        # 1. Executive Overview + FX Toggle + Currency Switcher
        t0 = time.time()
        page.goto(f"{LIVE_URL}/", wait_until="domcontentloaded", timeout=60000)
        page.get_by_text("USD 30.42B").first.wait_for(timeout=60000)
        page.get_by_role("button", name="USD Historical FX View").click()
        page.get_by_text("Converted USD Subtotals").first.wait_for(timeout=20000)
        page.get_by_role("button", name="Native Currency View").first.click()
        page.get_by_label("Currency filter").select_option("EUR")
        page.get_by_text("EUR 10.15B").first.wait_for(timeout=30000)
        page.get_by_label("Currency filter").select_option("USD")
        page.get_by_text("USD 30.42B").first.wait_for(timeout=30000)
        page.screenshot(path=str(AUDIT_DIR / "live_01_overview.png"), full_page=False)
        page_results.append({"page": "Executive Overview", "status": "PASS", "duration_s": round(time.time() - t0, 2)})

        # 2-12. All remaining 11 pages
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
            tp = time.time()
            page.get_by_role("button", name=nav_name).click()
            page.get_by_text(expected_text).first.wait_for(timeout=30000)

            if nav_name == "Global Funding Map":
                page.wait_for_selector(".leaflet-container", timeout=20000)
                page.wait_for_selector("img.leaflet-tile", timeout=15000)
                page.wait_for_function(
                    "() => { const t = Array.from(document.querySelectorAll('img.leaflet-tile')); return t.length > 0 && t.every(i => i.complete && i.naturalWidth > 0); }",
                    timeout=20000,
                )
                assert page.get_by_text("Configure Google Maps Platform").count() == 0
                page.get_by_text("Donor-to-Recipient Stakeholder Flows").first.wait_for(timeout=10000)
                page.get_by_text("Subnational Geocoded Project Hotspots").first.wait_for(timeout=10000)
                page.get_by_role("button", name="IN", exact=True).click()
                page.get_by_text("Drilled down to country:").first.wait_for(timeout=15000)
                page.screenshot(path=str(AUDIT_DIR / "live_02_map.png"), full_page=False)
                page.get_by_role("button", name="Clear selection").click()
            elif nav_name == "Sector Intelligence":
                page.get_by_text("Comparable Sector Funding Gaps").first.wait_for(timeout=15000)
            elif nav_name == "Predictive Intelligence":
                page.get_by_text("Permutation Feature Importance").first.wait_for(timeout=15000)
                page.screenshot(path=str(AUDIT_DIR / "live_09_predictive.png"), full_page=False)
            elif nav_name == "Reports & Downloads":
                page.screenshot(path=str(AUDIT_DIR / "live_12_reports.png"), full_page=False)
            elif nav_name == "Global Mismatch Map":
                page.wait_for_selector(".leaflet-container", timeout=20000)
                page.wait_for_selector("img.leaflet-tile", timeout=15000)
                page.wait_for_function(
                    "() => { const t = Array.from(document.querySelectorAll('img.leaflet-tile')); return t.length > 0 && t.every(i => i.complete && i.naturalWidth > 0); }",
                    timeout=20000,
                )
                page.screenshot(path=str(AUDIT_DIR / "live_16_mismatch_map.png"), full_page=False)
            elif nav_name == "Statistical Analysis":
                page.screenshot(path=str(AUDIT_DIR / "live_17_stats.png"), full_page=False)
            elif nav_name == "Evidence Recommendations":
                page.screenshot(path=str(AUDIT_DIR / "live_18_recommendations.png"), full_page=False)
            elif nav_name == "AI Research Assistant":
                page.get_by_role("button", name="Query Evidence").click()
                page.get_by_text("Verified Data Findings").first.wait_for(timeout=20000)
                page.screenshot(path=str(AUDIT_DIR / "live_19_ai_assistant.png"), full_page=False)
            elif nav_name == "Proposal Intelligence":
                page.screenshot(path=str(AUDIT_DIR / "live_20_proposals.png"), full_page=False)
            elif nav_name == "Impact Monitoring":
                page.screenshot(path=str(AUDIT_DIR / "live_21_impact.png"), full_page=False)
            elif nav_name == "Poverty & Aid Analysis":
                page.screenshot(path=str(AUDIT_DIR / "live_22_poverty.png"), full_page=False)
            elif nav_name == "Healthcare & Aid Analysis":
                page.screenshot(path=str(AUDIT_DIR / "live_23_health.png"), full_page=False)
            elif nav_name == "Spark Performance Lab":
                page.screenshot(path=str(AUDIT_DIR / "live_24_spark.png"), full_page=False)

            page_results.append({"page": nav_name, "status": "PASS", "duration_s": round(time.time() - tp, 2)})

        # Unified Global Search check
        gs = page.get_by_label("Unified global search")
        gs.fill("India")
        page.get_by_label("Global search results").wait_for(timeout=15000)
        page.get_by_label("Clear global search").click()

        # Horizontal top nav + dark mode + zero horizontal overflow
        top_nav = page.get_by_label("Top navigation bar")
        top_nav.get_by_role("link", name="Executive Overview").click()
        page.get_by_text("USD 30.42B").first.wait_for(timeout=20000)
        page.get_by_label("Toggle dark mode").click()
        assert "dark" in (page.evaluate("document.documentElement.className") or "")
        overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        assert overflow <= 0, f"Unexpected horizontal overflow: {overflow}px"

        # SPA deep-route fallback on Vercel
        page.goto(f"{LIVE_URL}/reports", wait_until="domcontentloaded", timeout=30000)
        page.get_by_text("USD 30.42B").first.wait_for(timeout=30000)

        context.tracing.stop(path=str(trace_path))
        browser.close()

    summary = {
        "live_frontend_url": LIVE_URL,
        "total_duration_s": round(time.time() - started_at, 2),
        "pages_verified": len(page_results),
        "page_results": page_results,
        "backend_api_calls": len(api_calls),
        "non_2xx_3xx_responses": http_errors,
        "request_failures": request_failures,
        "console_errors": console_errors,
        "page_errors": page_errors,
        "trace_file": str(trace_path),
    }
    report_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    assert len(page_results) == 24
    assert len(api_calls) > 0
    assert http_errors == [], f"Unexpected HTTP >=400 errors: {http_errors}"
    assert request_failures == [], f"Unexpected request failures: {request_failures}"
    assert console_errors == [], f"Unexpected browser console errors: {console_errors}"
    assert page_errors == [], f"Unexpected browser page errors: {page_errors}"
