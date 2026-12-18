"""Grounded RAG AI Research Assistant using Scikit-Learn TF-IDF over Docs + Live DataStore Facts.

Retrieves verified numerical metrics from AIDINTEL Parquet marts and authoritative project
documentation chunks without external LLM hallucination, citing exact sources, scopes, and limitations.
"""

import datetime
import html
import io
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

from backend.app.core.config import settings
from backend.app.services import analytics_service as ana_svc
from backend.app.services import development_service as dev_svc
from backend.app.services.data_store import DataStore

DOC_FILES = [
    "PROJECT_OVERVIEW.md",
    "DATASET_DOCUMENTATION.md",
    "METHODOLOGY.md",
    "ROOT_CAUSE_FINDINGS.md",
    "DATA_DICTIONARY.md",
    "ML_MODEL_DOCUMENTATION.md",
    "SYSTEM_ARCHITECTURE.md",
    "FINAL_AUDIT_REPORT.md",
]


class GroundedRagIndex:
    """Deterministic TF-IDF index over AIDINTEL markdown documentation & structured Gold marts."""

    def __init__(self, store: DataStore) -> None:
        self.chunks: List[Dict[str, str]] = []
        base = settings.base_dir
        for fname in DOC_FILES:
            p = base / fname
            if not p.exists():
                continue
            text = p.read_text(encoding="utf-8", errors="ignore")
            sections = re.split(r"\n(?=#{1,3}\s+)", text)
            for idx, sec in enumerate(sections):
                clean = sec.strip()
                if len(clean) < 40:
                    continue
                first_line = clean.splitlines()[0].lstrip("# ").strip()
                self.chunks.append({
                    "source_type": "documentation",
                    "source": f"{fname} :: {first_line[:80]}",
                    "text": clean[:1200],
                    "chunk_id": f"doc-{fname}-{idx}",
                })

        # Add compact analytical summary chunks from DataStore so cross-cutting queries match cleanly
        ctry_need = store.dev_tables.get("country_need_index_summary", pd.DataFrame())
        if not ctry_need.empty:
            top10 = ctry_need.sort_values("need_index", ascending=False).head(10)
            lines = [
                f"{r['country_name']} ({r['country_code']}): Need Index {r['need_index']}, "
                f"Aid/Cap ${r['aid_per_capita_usd']}, Mismatch {r['mismatch_score']} ({r['mismatch_category']})"
                for _, r in top10.iterrows()
            ]
            self.chunks.append({
                "source_type": "dataset",
                "source": "output/development_need/country_need_index_summary (Top 10 Highest Need Countries)",
                "text": "Top 10 highest measured Development Need Index countries in World Bank WDI + IATI dataset:\n" + "\n".join(lines),
                "chunk_id": "data-top-need",
            })

        util_df = store.out_tables.get("utilization_overall_by_currency", pd.DataFrame())
        if not util_df.empty:
            ulines = [
                f"{r['currency']}: {r['comparable_activities']} comparable activities, "
                f"Budget {r['comparable_budget_2015_2026']}, Disb {r['comparable_disbursement_2015_2026']}, "
                f"Gap {r['comparable_funding_gap']}"
                for _, r in util_df.head(8).iterrows()
            ]
            self.chunks.append({
                "source_type": "dataset",
                "source": "output/utilization/utilization_overall_by_currency",
                "text": "Verified native-currency comparable 2015-2026 budget utilization & funding gaps:\n" + "\n".join(ulines),
                "chunk_id": "data-utilization",
            })

        texts = [c["text"] for c in self.chunks] or ["AIDINTEL global development aid platform"]
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=8000)
        self.matrix = self.vectorizer.fit_transform(texts)

    def retrieve(self, query: str, top_k: int = 4) -> List[Dict[str, Any]]:
        q_vec = self.vectorizer.transform([query])
        sims = linear_kernel(q_vec, self.matrix).flatten()
        order = np.argsort(-sims)[:top_k]
        out: List[Dict[str, Any]] = []
        for idx in order:
            score = float(sims[idx])
            if score <= 0.01 and len(out) >= 1:
                continue
            item = dict(self.chunks[int(idx)])
            item["relevance_score"] = round(score, 4)
            out.append(item)
        return out


_INDEX_CACHE: Dict[int, GroundedRagIndex] = {}


def _get_rag_index(store: DataStore) -> GroundedRagIndex:
    key = id(store)
    if key not in _INDEX_CACHE:
        _INDEX_CACHE[key] = GroundedRagIndex(store)
    return _INDEX_CACHE[key]


def _extract_entities(store: DataStore, query: str, country_hint: Optional[str], donor_hint: Optional[str], sector_hint: Optional[str]):
    q_low = query.lower()
    ctry_df = store.dev_tables.get("country_need_index_summary", pd.DataFrame())

    matched_country = country_hint.strip().upper() if country_hint and country_hint.strip() else None
    if not matched_country and not ctry_df.empty:
        # Match ISO-2 token or full country name cleanly
        tokens = set(re.findall(r"\b[A-Z]{2}\b", query))
        valid_codes = set(ctry_df["country_code"].tolist())
        iso_hits = [t for t in tokens if t in valid_codes and t not in {"AI", "ML", "US", "UK", "EU", "UN", "FX", "OR", "IN"}]
        if iso_hits:
            matched_country = iso_hits[0]
        else:
            for _, r in ctry_df.iterrows():
                cname = str(r.get("country_name") or "").lower()
                if cname and len(cname) >= 4 and cname in q_low:
                    matched_country = str(r["country_code"])
                    break
            if not matched_country and re.search(r"\bindia\b", q_low):
                matched_country = "IN"

    matched_donor = donor_hint.strip() if donor_hint and donor_hint.strip() else None
    if not matched_donor:
        don_tbl = store.out_tables.get("tx_by_donor", pd.DataFrame())
        if not don_tbl.empty:
            for name in don_tbl["reporting_org_name"].dropna().unique().tolist():
                nlow = str(name).lower()
                if len(nlow) >= 5 and nlow in q_low:
                    matched_donor = str(name)
                    break

    matched_sector = sector_hint.strip() if sector_hint and sector_hint.strip() else None
    if not matched_sector:
        sector_keywords = {
            "Health & Reproductive Health": ["health", "mortality", "nutrition", "hiv", "reproductive", "clinic"],
            "Education & Skills": ["education", "school", "enrollment", "literacy", "training"],
            "Water Supply & Sanitation": ["water", "wash", "sanitation", "hygiene", "drinking"],
            "Energy & Physical Infrastructure": ["energy", "electricity", "power", "transport", "infrastructure"],
            "Poverty, Social & Livelihoods": ["poverty", "agriculture", "employment", "livelihood", "social protection"],
        }
        for dom, kws in sector_keywords.items():
            if any(k in q_low for k in kws):
                matched_sector = dom
                break

    return matched_country, matched_donor, matched_sector


def answer_research_query(
    store: DataStore,
    query: str,
    country_code: Optional[str] = None,
    donor: Optional[str] = None,
    sector_domain: Optional[str] = None,
) -> Dict[str, Any]:
    """Retrieve grounded evidence across DataStore marts & docs and construct cited response."""
    q_clean = query.strip()
    idx = _get_rag_index(store)
    doc_hits = idx.retrieve(q_clean, top_k=4)
    c_code, d_name, s_dom = _extract_entities(store, q_clean, country_code, donor, sector_domain)

    facts: List[str] = []
    sources_cited: List[str] = []
    country_ctx = None
    donor_ctx = None
    sector_ctx = None

    # 1. Country factual grounding
    if c_code:
        try:
            ca = dev_svc.get_country_analysis_payload(store, country_code=c_code)
            c = ca["country"]
            country_ctx = {
                "country_code": c["country_code"],
                "country_name": c["country_name"],
                "region_name": c["region_name"],
                "income_level_name": c["income_level_name"],
                "need_index": c["need_index"],
                "aid_per_capita_usd": c["aid_per_capita_usd"],
                "weighted_budget_usd": c["weighted_budget_usd"],
                "weighted_disbursement_usd": c["weighted_disbursement_usd"],
                "mismatch_score": c["mismatch_score"],
                "mismatch_category": c["mismatch_category"],
                "donor_count": c["donor_count"],
                "donor_hhi": c["donor_hhi"],
            }
            facts.append(
                f"{c['country_name']} ({c['country_code']}): Development Need Index = {c['need_index']}/100, "
                f"FX-converted net disbursements (2015–2026) = ${c['weighted_disbursement_usd']:,.2f} "
                f"(${c['aid_per_capita_usd']}/capita across {c['activity_count']} activities, {c['donor_count']} donors), "
                f"Mismatch Category = {c['mismatch_category']}."
            )
            sources_cited.append("output/development_need/country_need_index_summary (PySpark + WDI)")
        except Exception:
            pass

    # 2. Donor factual grounding
    don_df = store.out_tables.get("utilization_by_donor", pd.DataFrame())
    if d_name and not don_df.empty:
        sub = don_df[
            (don_df["currency"] == "USD")
            & (don_df["reporting_org_name"].fillna("").str.lower().str.contains(d_name.lower(), regex=False))
        ]
        if not sub.empty:
            r = sub.iloc[0]
            donor_ctx = {
                "reporting_org_ref": r.get("reporting_org_ref"),
                "reporting_org_name": r.get("reporting_org_name"),
                "comparable_activities": int(r.get("comparable_activities", 0)),
                "comparable_budget_usd": float(r.get("aligned_budget_2015_2026", 0.0)),
                "comparable_disbursement_usd": float(r.get("net_disbursement_2015_2026", 0.0)),
                "utilization_pct": ana_svc.clean_value(r.get("utilization_pct")),
            }
            facts.append(
                f"Donor {donor_ctx['reporting_org_name']} (USD comparable): {donor_ctx['comparable_activities']} activities, "
                f"Budget ${donor_ctx['comparable_budget_usd']:,.2f}, Net Disbursement ${donor_ctx['comparable_disbursement_usd']:,.2f}, "
                f"Utilization {donor_ctx['utilization_pct']}%."
            )
            sources_cited.append("output/utilization/utilization_by_donor (USD)")
    elif not don_df.empty and re.search(r"\b(donor|donors|top|who funds|provider|providers|agency|agencies)\b", q_clean.lower()):
        top_d = don_df[don_df["currency"] == "USD"].sort_values("net_disbursement_2015_2026", ascending=False).head(3)
        if not top_d.empty:
            d_list = "; ".join(
                f"{r['reporting_org_name']} (${float(r['net_disbursement_2015_2026']):,.0f}, util {ana_svc.clean_value(r.get('utilization_pct'))}%)"
                for _, r in top_d.iterrows()
            )
            facts.append(f"Top USD comparable donors (2015–2026): {d_list}.")
            sources_cited.append("output/utilization/utilization_by_donor (USD)")

    # 3. Sector factual grounding
    sec_res = dev_svc.get_sector_analysis_payload(store, scope="multi_country_co_recipient" if c_code != "IN" else "all_countries", country=c_code)
    if s_dom:
        match_sec = next((d for d in sec_res["domain_summaries"] if d["sector_domain"] == s_dom), None)
        if match_sec:
            sector_ctx = match_sec
            facts.append(
                f"Sector '{match_sec['sector_domain']}': ${match_sec['total_disbursement_usd']:,.2f} net disbursements "
                f"across {match_sec['countries_receiving_aid']} countries, avg domain need {match_sec['avg_domain_need_score']}, "
                f"Spearman need-vs-aid/capita rho={match_sec['spearman_need_vs_aid_pc']} (p={match_sec['spearman_p_value']})."
            )
            sources_cited.append("output/development_need/sector_need_mismatch")

    # 4. General platform KPI & Statistical grounding whenever global/mismatch/gap asked
    if not facts or any(w in q_clean.lower() for w in ["gap", "need", "mismatch", "stat", "correlat", "overview", "summary", "how much"]):
        ov_usd = ana_svc.get_overview(store, currency="USD")
        facts.append(
            f"USD Portfolio Summary (2015–2026): Comparable Budget ${ov_usd['comparable_budget']:,.2f}, "
            f"Comparable Net Disbursement ${ov_usd['comparable_disbursement']:,.2f}, "
            f"Utilization {ov_usd['comparable_utilization_pct']}%, Unbudgeted Disbursement ${ov_usd['unbudgeted_disbursement']:,.2f}."
        )
        sources_cited.append("output/utilization/utilization_overall_by_currency (USD)")

        if any(w in q_clean.lower() for w in ["need", "mismatch", "stat", "correlat", "underserved", "align"]):
            st = dev_svc.get_statistical_analysis_payload(store, scope="multi_country_co_recipient")
            sp = st["correlation_tests"][1]
            pe = st["correlation_tests"][0]
            facts.append(
                f"Need vs. Aid Statistical Evidence (184 multi-country co-recipients, n={sp['sample_n']}): "
                f"Spearman rho = {sp['statistic']} (p={sp['p_value']}), Pearson r (log) = {pe['statistic']} (p={pe['p_value']}), "
                f"OLS R^2 = {st['ols_regression'].get('r_squared')}."
            )
            sources_cited.append("output/development_need/country_need_index_summary + SciPy validation")

    for dh in doc_hits:
        if dh["source"] not in sources_cited:
            sources_cited.append(dh["source"])

    # Build transparent grounded narrative
    answer_parts = [
        f"Evidence retrieved for query: \"{q_clean}\" (strictly grounded in verified AIDINTEL datasets & documentation; zero synthetic values).",
        "",
        "Verified Analytical Findings:",
    ]
    for f_line in facts:
        answer_parts.append(f"- {f_line}")

    if doc_hits:
        answer_parts.append("")
        answer_parts.append("Relevant Knowledge Base Excerpts:")
        for dh in doc_hits[:2]:
            snippet = " ".join(dh["text"].splitlines()[:3])[:260]
            answer_parts.append(f"- [{dh['source']}] {snippet}...")

    epistemic_limits = [
        "All 8,215 IATI activities are anchored to India (IN); multi-country partner flows represent fractional country_pct allocations rather than total global ODA.",
        "Transactions.csv contains 100% IATI type '3' Disbursements; Commitments ('2'/'11') and Expenditures ('4') are not equivalent and are absent as dated ledger rows.",
        "Statistical correlation or funding mismatch does not establish causation, fraud, or intentional donor bias.",
    ]

    return {
        "query": q_clean,
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "retrieval_mode": "Deterministic Hybrid Entity + Scikit-Learn TF-IDF RAG (Zero External LLM Hallucination)",
        "entities_detected": {"country_code": c_code, "donor": d_name, "sector_domain": s_dom},
        "answer_summary": "\n".join(answer_parts),
        "verified_facts": facts,
        "country_context": country_ctx,
        "donor_context": donor_ctx,
        "sector_context": sector_ctx,
        "retrieved_documents": doc_hits,
        "sources_cited": sources_cited,
        "limitations": epistemic_limits,
    }


def export_research_report_bytes(payload: Dict[str, Any], fmt: str = "md") -> bytes:
    """Export grounded RAG research assistant output as Markdown or PDF."""
    if fmt == "md":
        lines = [
            "# AIDINTEL Evidence-Backed Research Brief",
            f"**Query:** {payload['query']}",
            f"**Generated UTC:** {payload['generated_utc']}",
            f"**Retrieval Engine:** {payload['retrieval_mode']}",
            "",
            "## Verified Analytical Findings",
            *[f"- {x}" for x in payload["verified_facts"]],
            "",
            "## Retrieved Knowledge Sources",
            *[f"- `{s}`" for s in payload["sources_cited"]],
            "",
            "## Methodological Boundaries & Limitations",
            *[f"- {lim}" for lim in payload["limitations"]],
        ]
        return "\n".join(lines).encode("utf-8")

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, leftMargin=40, rightMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    esc = lambda s: html.escape(str(s), quote=False)
    story = [
        Paragraph("<b>AIDINTEL Evidence-Backed Research Brief</b>", styles["Title"]),
        Paragraph(f"<b>Query:</b> {esc(payload['query'])}", styles["Normal"]),
        Paragraph(f"<b>Generated UTC:</b> {esc(payload['generated_utc'])}", styles["Normal"]),
        Spacer(1, 12),
        Paragraph("<b>Verified Analytical Findings</b>", styles["Heading2"]),
    ]
    for f in payload["verified_facts"]:
        story.append(Paragraph(f"• {esc(f)}", styles["Normal"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>Data Sources &amp; Documentation Cited</b>", styles["Heading2"]))
    for s in payload["sources_cited"]:
        story.append(Paragraph(f"• {esc(s)}", styles["Normal"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>Limitations &amp; Epistemic Guardrails</b>", styles["Heading2"]))
    for lim in payload["limitations"]:
        story.append(Paragraph(f"• {esc(lim)}", styles["Normal"]))
    doc.build(story)
    return buf.getvalue()
