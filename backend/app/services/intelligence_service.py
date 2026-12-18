"""Proposal Intelligence, Impact Monitoring, Geospatial Slice, Stakeholder Network & Global Search."""

import datetime
import html
import io
import math
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from fastapi import HTTPException
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from backend.app.core.config import settings
from backend.app.services import analytics_service as ana_svc
from backend.app.services import development_service as dev_svc
from backend.app.services.data_store import DataStore
from backend.app.services.fx_service import load_fx_table


def _map_sector_code_to_domain(code: Any, vocab: Any) -> str:
    v = str(vocab or "").strip()
    c = str(code or "").strip().upper()
    p2 = c[:2]
    if v == "1":
        if p2 in {"12", "13"}:
            return "Health & Reproductive Health"
        if p2 == "11":
            return "Education & Skills"
        if p2 == "14":
            return "Water Supply & Sanitation"
        if p2 in {"21", "22", "23"}:
            return "Energy & Physical Infrastructure"
        if p2 in {"16", "24", "25", "31", "32", "33", "51", "52", "53"}:
            return "Poverty, Social & Livelihoods"
    return "Governance, Environment & Multi-Sector"


def get_proposal_intelligence_payload(
    store: DataStore,
    country_code: str = "IN",
    sector_domain: str = "Health & Reproductive Health",
    target_budget_usd: float = 5_000_000.0,
    project_title: str = "Proposed Development Intervention",
) -> Dict[str, Any]:
    """Match a proposed intervention against empirical IATI donor history, delays, WDI needs & partners."""
    cc = country_code.strip().upper()
    ca = dev_svc.get_country_analysis_payload(store, country_code=cc)
    ctry = ca["country"]

    net_df = store.donor_recipient_network
    fx_raw = load_fx_table()
    fx_df = fx_raw[["currency", "year", "usd_per_unit"]] if not fx_raw.empty else pd.DataFrame()

    # Join act_summary (USD or FX-converted) with clean_countries & mapped primary_sector_domain
    act_ids_ctry = set(store.clean_countries[store.clean_countries["country_code"] == cc]["iati_identifier"])
    act_df = store.act_summary.merge(
        store.clean_activity[["iati_identifier", "primary_sector_vocabulary"]],
        on="iati_identifier",
        how="left",
    )
    act_df["sector_domain"] = [
        _map_sector_code_to_domain(c, v)
        for c, v in zip(act_df["primary_sector_code"], act_df["primary_sector_vocabulary"])
    ]

    # Exact country + sector activities, falling back cleanly to sector-wide if country sample < 3
    matched = act_df[act_df["iati_identifier"].isin(act_ids_ctry) & (act_df["sector_domain"] == sector_domain)].copy()
    match_scope = f"{cc} + {sector_domain}"
    if len(matched) < 3:
        matched = act_df[act_df["sector_domain"] == sector_domain].copy()
        match_scope = f"Portfolio-wide {sector_domain} fallback (fewer than 3 historical {cc}+{sector_domain} activities)"

    # Convert comparable budget/disb to USD roughly via latest available FX rate per currency
    latest_fx = (
        fx_df.sort_values("year").groupby("currency").tail(1).set_index("currency")["usd_per_unit"].to_dict()
        if not fx_df.empty
        else {"USD": 1.0}
    )
    matched["fx_rate"] = matched["currency"].map(lambda x: latest_fx.get(x))
    matched = matched[matched["fx_rate"].notna() & (matched["fx_rate"] > 0)].copy()
    matched["bud_usd"] = matched["aligned_budget_2015_2026"].astype(float) * matched["fx_rate"]
    matched["disb_usd"] = matched["net_disbursement_2015_2026"].astype(float) * matched["fx_rate"]

    don_grp = (
        matched.groupby(["reporting_org_ref", "reporting_org_name"], dropna=False, as_index=False)
        .agg(
            activities=("iati_identifier", "nunique"),
            total_budget_usd=("bud_usd", "sum"),
            total_disbursement_usd=("disb_usd", "sum"),
            median_award_usd=("disb_usd", "median"),
            avg_start_delay_days=("start_delay_days", "mean"),
        )
        .sort_values(["total_disbursement_usd", "activities"], ascending=False)
    )

    donor_recs = []
    for _, r in don_grp.head(12).iterrows():
        med = float(r["median_award_usd"]) if pd.notna(r["median_award_usd"]) else 0.0
        scale_ratio = min(target_budget_usd, med) / max(target_budget_usd, med, 1.0)
        util = (float(r["total_disbursement_usd"]) / float(r["total_budget_usd"]) * 100.0) if float(r["total_budget_usd"]) > 0 else None
        delay = round(float(r["avg_start_delay_days"]), 1) if pd.notna(r["avg_start_delay_days"]) else None
        score = round(min(100.0, 40.0 * min(1.0, float(r["activities"]) / 10.0) + 35.0 * scale_ratio + 25.0 * (1.0 if (util or 0) >= 60 else 0.5)), 1)
        donor_recs.append({
            "reporting_org_ref": r["reporting_org_ref"],
            "reporting_org_name": r["reporting_org_name"] or r["reporting_org_ref"],
            "historical_activities": int(r["activities"]),
            "total_disbursement_usd": round(float(r["total_disbursement_usd"]), 2),
            "median_activity_disb_usd": round(med, 2),
            "historical_utilization_pct": round(util, 1) if util is not None else None,
            "avg_start_delay_days": delay,
            "alignment_fit_score": score,
        })
    donor_recs.sort(key=lambda x: x["alignment_fit_score"], reverse=True)

    # Implementing partners from PySpark Gold donor_recipient_network
    partners: List[Dict[str, Any]] = []
    if not net_df.empty:
        p_sub = net_df[(net_df["country_code"] == cc) & (net_df["sector_domain"] == sector_domain)]
        if p_sub.empty:
            p_sub = net_df[net_df["sector_domain"] == sector_domain]
        p_sub = p_sub[p_sub["receiver_label"] != "Unspecified Implementing Receiver"].groupby("receiver_label", as_index=False).agg(
            activities=("activity_count", "sum"),
            weighted_disbursement_usd=("weighted_disbursement_usd", "sum"),
        ).sort_values("weighted_disbursement_usd", ascending=False).head(8)
        partners = ana_svc.df_to_records(p_sub)

    delayed_share = round(float((matched["start_delay_days"].fillna(0) > 180).mean() * 100.0), 1) if not matched.empty else 0.0
    unbudgeted_share = round(float((matched["comparability_status"] == "UNBUDGETED_TRANSACTION_ACTIVITY").mean() * 100.0), 1) if not matched.empty else 0.0

    # Relevant WDI indicator baselines for logical framework baseline section
    sec_to_dom_need = {
        "Health & Reproductive Health": ("health_need_score", ["SH.DYN.MORT", "SP.DYN.LE00.IN"]),
        "Education & Skills": ("education_need_score", ["SE.SEC.ENRR", "SE.PRM.ENRR"]),
        "Water Supply & Sanitation": ("water_need_score", ["SH.H2O.BASW.ZS"]),
        "Energy & Physical Infrastructure": ("energy_infra_need_score", ["EG.ELC.ACCS.ZS"]),
        "Poverty, Social & Livelihoods": ("poverty_econ_need_score", ["SI.POV.DDAY", "NY.GDP.PCAP.CD", "SL.UEM.TOTL.ZS"]),
        "Governance, Environment & Multi-Sector": ("need_index", ["NY.GDP.PCAP.CD", "SI.POV.DDAY"]),
    }
    need_col, rel_codes = sec_to_dom_need.get(sector_domain, ("need_index", ["NY.GDP.PCAP.CD"]))
    baseline_metrics = {
        code: ctry["indicators"].get(code)
        for code in rel_codes
        if code in ctry["indicators"]
    }

    return {
        "proposal_input": {
            "project_title": project_title,
            "country_code": cc,
            "country_name": ctry["country_name"],
            "sector_domain": sector_domain,
            "target_budget_usd": round(target_budget_usd, 2),
        },
        "country_need_context": {
            "need_index": ctry["need_index"],
            "domain_need_score": ctry.get(need_col),
            "mismatch_category": ctry["mismatch_category"],
            "aid_per_capita_usd": ctry["aid_per_capita_usd"],
            "donor_hhi": ctry["donor_hhi"],
            "baseline_wdi_indicators": baseline_metrics,
        },
        "historical_delivery_risks": {
            "match_scope": match_scope,
            "sample_activities": int(len(matched)),
            "major_start_delay_pct_gt_180d": delayed_share,
            "unbudgeted_tx_share_pct": unbudgeted_share,
            "guidance_note": (
                f"In {match_scope}, {delayed_share}% of comparable historical activities experienced >180-day start delays "
                f"and {unbudgeted_share}% reported disbursements without prior budget rows."
            ),
        },
        "recommended_donors": donor_recs,
        "recommended_implementing_partners": partners,
        "concept_brief": {
            "problem_statement": (
                f"{ctry['country_name']} ({cc}) records a composite Need Index of {ctry['need_index']}/100 "
                f"(domain score {ctry.get(need_col)}/100 in {sector_domain}) and receives ${ctry['aid_per_capita_usd']}/capita "
                f"within the tracked IATI portfolio ({ctry['mismatch_category']})."
            ),
            "suggested_lfa_objectives": [
                f"Align {sector_domain} intervention scale (${target_budget_usd:,.0f}) with top-matched donors ({', '.join(d['reporting_org_name'] for d in donor_recs[:3])}).",
                "Track World Bank WDI domain indicators annually alongside IATI disbursement vs. planned budget milestones.",
                "Mitigate >180-day mobilization risk via pre-agreed multi-year budget schedules (IATI type 1 & 2 budgets).",
            ],
        },
        "provenance": ca["provenance"],
    }


def export_proposal_brief_bytes(payload: Dict[str, Any], fmt: str = "md") -> bytes:
    inp = payload["proposal_input"]
    if fmt == "md":
        lines = [
            f"# AIDINTEL Proposal Intelligence Brief: {inp['project_title']}",
            f"**Country:** {inp['country_name']} ({inp['country_code']}) | **Sector:** {inp['sector_domain']} | **Target Budget:** ${inp['target_budget_usd']:,.2f}",
            "",
            "## Need Context & Problem Statement",
            payload["concept_brief"]["problem_statement"],
            "",
            "## Top Historically Aligned Donors",
            *[
                f"- **{d['reporting_org_name']}** (Fit {d['alignment_fit_score']}/100, {d['historical_activities']} projects, Median Disb ${d['median_activity_disb_usd']:,.0f}, Utilization {d['historical_utilization_pct']}%)"
                for d in payload["recommended_donors"][:6]
            ],
            "",
            "## Delivery Risk & Governance Note",
            payload["historical_delivery_risks"]["guidance_note"],
        ]
        return "\n".join(lines).encode("utf-8")

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, leftMargin=40, rightMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    esc = lambda s: html.escape(str(s), quote=False)
    story = [
        Paragraph(f"<b>Proposal Intelligence Brief: {esc(inp['project_title'])}</b>", styles["Title"]),
        Paragraph(f"{esc(inp['country_name'])} ({esc(inp['country_code'])}) · {esc(inp['sector_domain'])} · Target ${inp['target_budget_usd']:,.0f}", styles["Normal"]),
        Spacer(1, 10),
        Paragraph(esc(payload["concept_brief"]["problem_statement"]), styles["Normal"]),
        Spacer(1, 10),
        Paragraph("<b>Top Historically Aligned Donors</b>", styles["Heading2"]),
    ]
    for d in payload["recommended_donors"][:6]:
        story.append(
            Paragraph(
                f"• {esc(d['reporting_org_name'])} — Fit {d['alignment_fit_score']}/100 · {d['historical_activities']} projects · Median ${d['median_activity_disb_usd']:,.0f}",
                styles["Normal"],
            )
        )
    story.append(Spacer(1, 10))
    story.append(Paragraph(f"<b>Risk Note:</b> {esc(payload['historical_delivery_risks']['guidance_note'])}", styles["Normal"]))
    doc.build(story)
    return buf.getvalue()


def get_impact_monitoring_payload(store: DataStore, country_code: str = "IN") -> Dict[str, Any]:
    """Longitudinal 2015-2025 WDI outcome trajectories paired with aid disbursements & completion rates."""
    cc = country_code.strip().upper()
    ca = dev_svc.get_country_analysis_payload(store, country_code=cc)
    panel = store.dev_tables.get("country_need_and_aid_panel", pd.DataFrame())
    wdi_path = settings.base_dir / "data" / "wdi" / "wdi_indicators.parquet"
    wdi_raw = pd.read_parquet(wdi_path) if wdi_path.exists() else pd.DataFrame()

    # Filter country-level WDI outcome observations across 2015-2025
    outcome_specs = [
        ("SH.DYN.MORT", "Under-5 Mortality (per 1,000 births)", "lower_is_better"),
        ("SP.DYN.LE00.IN", "Life Expectancy at Birth (years)", "higher_is_better"),
        ("EG.ELC.ACCS.ZS", "Access to Electricity (% pop)", "higher_is_better"),
        ("SH.H2O.BASW.ZS", "Basic Drinking Water Services (% pop)", "higher_is_better"),
        ("SE.SEC.ENRR", "Secondary School Enrollment (% gross)", "higher_is_better"),
        ("SI.POV.DDAY", "Poverty Headcount $2.15/day (% pop)", "lower_is_better"),
    ]
    deltas: List[Dict[str, Any]] = []
    if not wdi_raw.empty:
        sub = wdi_raw[(wdi_raw["country_code"] == cc) & (wdi_raw["year"].between(2015, 2025))].sort_values("year")
        for code, label, polarity in outcome_specs:
            rows = sub[sub["indicator_code"] == code].dropna(subset=["value"])
            if len(rows) >= 2:
                first, last = rows.iloc[0], rows.iloc[-1]
                change = float(last["value"]) - float(first["value"])
                improved = (change < 0) if polarity == "lower_is_better" else (change > 0)
                deltas.append({
                    "indicator_code": code,
                    "label": label,
                    "baseline_year": int(first["year"]),
                    "baseline_value": round(float(first["value"]), 2),
                    "latest_year": int(last["year"]),
                    "latest_value": round(float(last["value"]), 2),
                    "absolute_change": round(change, 2),
                    "improved": bool(improved),
                    "observations": int(len(rows)),
                })

    # Project completion & lifecycle portfolio status for country
    c_ids = set(store.clean_countries[store.clean_countries["country_code"] == cc]["iati_identifier"])
    act_c = store.act_summary[store.act_summary["iati_identifier"].isin(c_ids)]
    status_counts = act_c.groupby("activity_status_name", dropna=False)["iati_identifier"].nunique().to_dict() if not act_c.empty else {}
    total_acts = int(act_c["iati_identifier"].nunique()) if not act_c.empty else 0
    closed_or_fin = int(status_counts.get("Closed", 0) + status_counts.get("Finalisation", 0))
    completion_rate = round((closed_or_fin / total_acts) * 100.0, 1) if total_acts > 0 else 0.0

    # Cumulative disbursement series paired with annual WDI series
    hist = pd.DataFrame(ca["historical_trend"])
    annual_series = []
    if not hist.empty:
        hist = hist.sort_values("year")
        hist["cumulative_disbursement_usd"] = hist["weighted_disbursement_usd"].fillna(0.0).cumsum().round(2)
        annual_series = ana_svc.df_to_records(hist)

    return {
        "country": ca["country"],
        "completion_rate_pct": completion_rate,
        "total_activities": total_acts,
        "status_breakdown": {str(k): int(v) for k, v in status_counts.items()},
        "wdi_outcome_deltas": deltas,
        "annual_series": annual_series,
        "non_causal_disclaimer": (
            "Observational Monitoring Only: Improvements or regressions in national WDI outcomes reflect "
            "domestic policy, macro trends, and total national expenditure alongside multi-donor aid — never isolated causal project impact."
        ),
        "provenance": ca["provenance"],
    }


def get_geospatial_filtered_map(
    store: DataStore,
    currency: str = "USD",
    year_start: int = 2015,
    year_end: int = 2026,
    sector_domain: Optional[str] = None,
    donor: Optional[str] = None,
    metric: str = "weighted_net_disbursement",
) -> Dict[str, Any]:
    """Geospatial map payload supporting Sector Domain, Donor, Currency & Need Mismatch metrics."""
    ccy = ana_svc.validate_currency(store, currency)
    ana_svc.validate_year_range(year_start, year_end)

    fact = store.fact_cy[
        (store.fact_cy["currency"] == ccy) & (store.fact_cy["year"].between(year_start, year_end))
    ].copy()
    if donor and donor.strip():
        dq = donor.strip().lower()
        fact = fact[
            (fact["reporting_org_ref"].fillna("").str.lower() == dq)
            | (fact["reporting_org_name"].fillna("").str.lower().str.contains(dq, regex=False))
        ]

    if sector_domain and sector_domain.strip():
        sec_df = store.clean_sectors.copy()
        sec_df["sector_domain"] = [
            _map_sector_code_to_domain(c, v)
            for c, v in zip(sec_df["sector_code"], sec_df["sector_vocabulary"])
        ]
        sd_q = sector_domain.strip()
        sec_df = sec_df[
            (sec_df["sector_domain"] == sd_q)
            | (sec_df["sector_domain"].str.lower().str.contains(sd_q.lower(), regex=False))
        ]
        act_agg = fact.groupby("iati_identifier", as_index=False).agg(
            eff_bud=("effective_budget_amount", "sum"),
            net_disb=("net_disbursement_amount", "sum"),
        )
        act_sec = act_agg.merge(sec_df[["iati_identifier", "sector_weight"]], on="iati_identifier", how="inner")
        act_sec["eff_bud"] = act_sec["eff_bud"] * act_sec["sector_weight"]
        act_sec["net_disb"] = act_sec["net_disb"] * act_sec["sector_weight"]
        act_agg = act_sec.groupby("iati_identifier", as_index=False)[["eff_bud", "net_disb"]].sum()
    else:
        act_agg = fact.groupby("iati_identifier", as_index=False).agg(
            eff_bud=("effective_budget_amount", "sum"),
            net_disb=("net_disbursement_amount", "sum"),
        )

    need_df = store.dev_tables.get("country_need_index_summary", pd.DataFrame())
    need_lookup = need_df.set_index("country_code")[["country_name", "need_index", "mismatch_score", "aid_per_capita_usd"]].to_dict(orient="index") if not need_df.empty else {}

    if act_agg.empty:
        return {"currency": ccy, "metric": metric, "total": 0, "items": []}

    joined = act_agg.merge(store.clean_countries, on="iati_identifier", how="inner")
    ctry = (
        joined.assign(
            w_bud=lambda d: d["eff_bud"] * d["country_weight"],
            w_disb=lambda d: d["net_disb"] * d["country_weight"],
        )
        .groupby("country_code", as_index=False)
        .agg(
            activity_count=("iati_identifier", "nunique"),
            weighted_budget=("w_bud", "sum"),
            weighted_net_disbursement=("w_disb", "sum"),
        )
    )
    ctry["funding_gap"] = ctry["weighted_budget"] - ctry["weighted_net_disbursement"]

    items = []
    for _, r in ctry.iterrows():
        cc = r["country_code"]
        meta = need_lookup.get(cc, {})
        items.append({
            "country_code": cc,
            "country_name": meta.get("country_name") or cc,
            "currency": ccy,
            "activity_count": int(r["activity_count"]),
            "weighted_budget": round(float(r["weighted_budget"]), 2),
            "weighted_net_disbursement": round(float(r["weighted_net_disbursement"]), 2),
            "funding_gap": round(float(r["funding_gap"]), 2),
            "need_index": ana_svc.clean_value(meta.get("need_index")),
            "mismatch_score": ana_svc.clean_value(meta.get("mismatch_score")),
            "aid_per_capita_usd": ana_svc.clean_value(meta.get("aid_per_capita_usd")),
        })
    sort_key = metric if metric in ("weighted_net_disbursement", "weighted_budget", "funding_gap", "mismatch_score") else "weighted_net_disbursement"
    items.sort(key=lambda x: x.get(sort_key) or 0.0, reverse=True)
    return {
        "currency": ccy,
        "year_start": year_start,
        "year_end": year_end,
        "sector_domain": sector_domain,
        "donor": donor,
        "metric": metric,
        "total": len(items),
        "items": items,
    }


def get_stakeholder_network_payload(
    store: DataStore,
    country_code: Optional[str] = None,
    donor: Optional[str] = None,
    sector_domain: Optional[str] = None,
    limit: int = 50,
) -> Dict[str, Any]:
    net = store.donor_recipient_network
    if net.empty:
        return {"total_edges": 0, "items": [], "lineage": store.medallion_lineage}
    df = net.copy()
    if country_code and country_code.strip():
        df = df[df["country_code"] == country_code.strip().upper()]
    if donor and donor.strip():
        dq = donor.strip().lower()
        df = df[
            df["reporting_org_name"].fillna("").str.lower().str.contains(dq, regex=False)
            | df["reporting_org_ref"].fillna("").str.lower().str.contains(dq, regex=False)
        ]
    if sector_domain and sector_domain.strip():
        df = df[df["sector_domain"] == sector_domain.strip()]
    df = df.sort_values("weighted_disbursement_usd", ascending=False)
    return {
        "total_edges": int(len(df)),
        "items": ana_svc.df_to_records(df.head(limit)),
        "lineage": store.medallion_lineage,
    }


def global_search_entities(store: DataStore, q: str, limit: int = 6) -> Dict[str, Any]:
    """Unified global search across Countries, Donors, Sectors, Activities, and WDI Indicators."""
    term = q.strip().lower()
    if not term:
        return {"query": q, "countries": [], "donors": [], "sectors": [], "activities": [], "indicators": []}

    need_df = store.dev_tables.get("country_need_index_summary", pd.DataFrame())
    ctry_hits = []
    if not need_df.empty:
        sub = need_df[
            need_df["country_code"].str.lower().str.contains(term, regex=False)
            | need_df["country_name"].fillna("").str.lower().str.contains(term, regex=False)
        ].head(limit)
        ctry_hits = [
            {"code": r["country_code"], "label": f"{r['country_name']} ({r['country_code']})", "need_index": ana_svc.clean_value(r["need_index"])}
            for _, r in sub.iterrows()
        ]

    don_df = store.out_tables.get("tx_by_donor", pd.DataFrame())
    don_hits = []
    if not don_df.empty:
        sub = (
            don_df[
                don_df["reporting_org_name"].fillna("").str.lower().str.contains(term, regex=False)
                | don_df["reporting_org_ref"].fillna("").str.lower().str.contains(term, regex=False)
            ][["reporting_org_ref", "reporting_org_name"]]
            .drop_duplicates()
            .head(limit)
        )
        don_hits = [{"ref": r["reporting_org_ref"], "label": r["reporting_org_name"] or r["reporting_org_ref"]} for _, r in sub.iterrows()]

    sec_df = store.clean_sectors
    sec_hits = []
    if not sec_df.empty:
        sub = (
            sec_df[
                sec_df["sector_code"].astype(str).str.lower().str.contains(term, regex=False)
                | sec_df["sector_name"].fillna("").str.lower().str.contains(term, regex=False)
            ][["sector_code", "sector_name"]]
            .drop_duplicates()
            .head(limit)
        )
        sec_hits = [{"code": r["sector_code"], "label": f"{r['sector_code']} · {r['sector_name']}"} for _, r in sub.iterrows()]

    act_df = store.clean_activity
    act_hits = []
    if not act_df.empty:
        sub = act_df[
            act_df["iati_identifier"].str.lower().str.contains(term, regex=False)
            | act_df["title_narrative"].fillna("").str.lower().str.contains(term, regex=False)
        ][["iati_identifier", "title_narrative"]].head(limit)
        act_hits = [{"id": r["iati_identifier"], "label": f"{r['iati_identifier']} · {(r['title_narrative'] or '')[:70]}"} for _, r in sub.iterrows()]

    return {
        "query": q,
        "countries": ctry_hits,
        "donors": don_hits,
        "sectors": sec_hits,
        "activities": act_hits,
    }
