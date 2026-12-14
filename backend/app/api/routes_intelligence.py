"""FastAPI routes for AI Research Assistant (RAG), Proposal Intelligence, Impact Monitoring, Stakeholder Network & Search."""

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field

from backend.app.services import intelligence_service as intel_svc
from backend.app.services import rag_service
from backend.app.services.data_store import DataStore, get_data_store

router = APIRouter(tags=["AI Research, Proposals, Impact & Geospatial"])


class AssistantQueryRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=500)
    country_code: Optional[str] = Field(default=None, max_length=3)
    donor: Optional[str] = Field(default=None, max_length=120)
    sector_domain: Optional[str] = Field(default=None, max_length=80)


@router.get("/search", summary="Unified global search across countries, donors, sectors & activities")
def unified_search(
    q: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(default=6, ge=1, le=20),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return intel_svc.global_search_entities(store, q=q, limit=limit)


@router.get("/geospatial/map-data", summary="Sector & donor filterable global aid map with need overlays")
def geospatial_map_data(
    currency: str = Query(default="USD"),
    year_start: int = Query(default=2015, ge=1990, le=2055),
    year_end: int = Query(default=2026, ge=1990, le=2055),
    sector_domain: Optional[str] = Query(default=None),
    donor: Optional[str] = Query(default=None),
    metric: str = Query(default="weighted_net_disbursement", pattern="^(weighted_net_disbursement|weighted_budget|funding_gap|mismatch_score)$"),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return intel_svc.get_geospatial_filtered_map(store, currency, year_start, year_end, sector_domain, donor, metric)


@router.get("/network/stakeholders", summary="Gold donor-provider-receiver-country-sector relationships")
def stakeholder_network(
    country_code: Optional[str] = Query(default=None),
    donor: Optional[str] = Query(default=None),
    sector_domain: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=250),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return intel_svc.get_stakeholder_network_payload(store, country_code, donor, sector_domain, limit)


@router.post("/assistant/query", summary="Grounded RAG Research Assistant query over datasets & docs")
def assistant_query(
    payload: AssistantQueryRequest,
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return rag_service.answer_research_query(
        store=store,
        query=payload.query,
        country_code=payload.country_code,
        donor=payload.donor,
        sector_domain=payload.sector_domain,
    )


@router.get("/assistant/export", summary="Download evidence-backed RAG research report (Markdown/PDF)")
def assistant_export(
    query: str = Query(..., min_length=3, max_length=500),
    format: str = Query(default="md", pattern="^(md|pdf)$"),
    country_code: Optional[str] = Query(default=None),
    donor: Optional[str] = Query(default=None),
    sector_domain: Optional[str] = Query(default=None),
    store: DataStore = Depends(get_data_store),
):
    res = rag_service.answer_research_query(store, query=query, country_code=country_code, donor=donor, sector_domain=sector_domain)
    content = rag_service.export_research_report_bytes(res, fmt=format)
    media = "text/markdown; charset=utf-8" if format == "md" else "application/pdf"
    return Response(
        content=content,
        media_type=media,
        headers={"Content-Disposition": f'attachment; filename="aidintel_research_brief.{format}"'},
    )


@router.get("/proposals/analyze", summary="Donor-aligned Proposal Intelligence & risk assessment")
def proposal_analyze(
    country_code: str = Query(default="IN", min_length=2, max_length=3),
    sector_domain: str = Query(default="Health & Reproductive Health"),
    target_budget_usd: float = Query(default=5_000_000.0, gt=0),
    project_title: str = Query(default="Proposed Development Intervention"),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return intel_svc.get_proposal_intelligence_payload(store, country_code, sector_domain, target_budget_usd, project_title)


@router.get("/proposals/export", summary="Download donor-aligned Proposal Intelligence Brief (Markdown/PDF)")
def proposal_export(
    country_code: str = Query(default="IN"),
    sector_domain: str = Query(default="Health & Reproductive Health"),
    target_budget_usd: float = Query(default=5_000_000.0, gt=0),
    project_title: str = Query(default="Proposed Development Intervention"),
    format: str = Query(default="md", pattern="^(md|pdf)$"),
    store: DataStore = Depends(get_data_store),
):
    res = intel_svc.get_proposal_intelligence_payload(store, country_code, sector_domain, target_budget_usd, project_title)
    content = intel_svc.export_proposal_brief_bytes(res, fmt=format)
    media = "text/markdown; charset=utf-8" if format == "md" else "application/pdf"
    return Response(
        content=content,
        media_type=media,
        headers={"Content-Disposition": f'attachment; filename="aidintel_proposal_brief_{country_code}.{format}"'},
    )


@router.get("/impact/monitoring", summary="Longitudinal 2015-2025 WDI outcome deltas & project completion monitoring")
def impact_monitoring(
    country_code: str = Query(default="IN", min_length=2, max_length=3),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return intel_svc.get_impact_monitoring_payload(store, country_code=country_code)


@router.get("/spark/performance", summary="Module 6: Real PySpark optimization benchmark results & Spark UI stage telemetry")
def spark_performance(store: DataStore = Depends(get_data_store)) -> Dict[str, Any]:
    if not store.spark_benchmarks:
        return {"spark_version": "unknown", "benchmarks": [], "storage_footprint_bytes": {}}
    return store.spark_benchmarks


@router.get("/geospatial/subnational", summary="Module 7: Subnational IATI coordinate pins & Commitments/Disbursements/Expenditure flow separation")
def geospatial_subnational(
    limit: int = Query(default=150, ge=10, le=500),
    sector: Optional[str] = Query(default=None),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    from backend.app.services.analytics_service import df_to_records
    clusters = store.subnational_clusters.copy()
    if sector and sector.strip() and not clusters.empty:
        sq = sector.strip().lower()
        clusters = clusters[clusters["top_sector"].fillna("").str.lower().str.contains(sq, regex=False)]
    return {
        "summary": store.subnational_summary,
        "clusters_total": int(len(clusters)),
        "clusters": df_to_records(clusters.head(limit)),
        "flow_separation": df_to_records(store.flow_separation),
    }
