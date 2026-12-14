"""FastAPI routes for AIDINTEL Development Need Intelligence & Mismatch Detection."""

import datetime
import json
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.core.database import DevelopmentIndicatorConfig, User, get_db
from backend.app.core.security import record_audit, require_roles
from backend.app.services import development_service as dev_svc
from backend.app.services import export_service as exp_svc
from backend.app.services.data_store import DataStore, get_data_store

router = APIRouter(prefix="/development", tags=["Development Need Intelligence"])


class WeightConfigSaveRequest(BaseModel):
    profile_name: str = Field(..., min_length=2, max_length=60, pattern=r"^[a-zA-Z0-9_.-]+$")
    weights: Dict[str, float]
    min_indicators: int = Field(default=4, ge=1, le=14)


@router.get("/indicators", summary="List integrated World Bank WDI indicators, weights & coverage")
def list_development_indicators(
    domain: Optional[str] = Query(default=None, description="poverty | health | education | infrastructure | economic | denominator"),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return dev_svc.get_indicators_payload(store, domain=domain)


@router.get("/need-index", summary="Compute/retrieve transparent Development Need Index (0-100) by country")
def get_need_index(
    scope: str = Query(default="multi_country_co_recipient", description="multi_country_co_recipient | all_countries"),
    region: Optional[str] = Query(default=None),
    income_level: Optional[str] = Query(default=None),
    weights: Optional[str] = Query(default=None, description="Optional JSON map of WDI indicator_code -> weight"),
    directions: Optional[str] = Query(default=None, description="Optional JSON map of indicator_code -> higher_is_more_need|higher_is_less_need"),
    min_indicators: int = Query(default=4, ge=1, le=14),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return dev_svc.get_need_index_payload(
        store=store,
        scope=scope,
        region=region,
        income_level=income_level,
        weights_json=weights,
        min_indicators=min_indicators,
        directions_json=directions,
        page=page,
        page_size=page_size,
    )


@router.get("/allocation-mismatch", summary="Detect Development Need vs Aid Intensity Mismatches")
def get_allocation_mismatch(
    scope: str = Query(default="multi_country_co_recipient"),
    mismatch_category: Optional[str] = Query(default=None),
    region: Optional[str] = Query(default=None),
    income_level: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    sort_by: str = Query(default="mismatch_score", pattern="^(mismatch_score|need_index|aid_per_capita|disbursement_usd|donor_hhi)$"),
    weights: Optional[str] = Query(default=None),
    min_indicators: int = Query(default=4, ge=1, le=14),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return dev_svc.get_allocation_mismatch_payload(
        store=store,
        scope=scope,
        mismatch_category=mismatch_category,
        region=region,
        income_level=income_level,
        search=search,
        sort_by=sort_by,
        weights_json=weights,
        min_indicators=min_indicators,
        page=page,
        page_size=page_size,
    )


@router.get("/country-analysis", summary="Single or comparative Country Need vs Aid & Historical Trends")
def get_country_analysis(
    country_code: str = Query(default="IN", min_length=2, max_length=3),
    compare_code: Optional[str] = Query(default=None, min_length=2, max_length=3),
    weights: Optional[str] = Query(default=None),
    min_indicators: int = Query(default=4, ge=1, le=14),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return dev_svc.get_country_analysis_payload(
        store=store,
        country_code=country_code,
        compare_code=compare_code,
        weights_json=weights,
        min_indicators=min_indicators,
    )


@router.get("/sector-analysis", summary="Sector-level Need vs Aid Mismatch Matrix across DAC domains")
def get_sector_analysis(
    scope: str = Query(default="multi_country_co_recipient"),
    sector_domain: Optional[str] = Query(default=None),
    country: Optional[str] = Query(default=None),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return dev_svc.get_sector_analysis_payload(
        store=store,
        scope=scope,
        sector_domain=sector_domain,
        country=country,
    )


@router.get("/statistical-analysis", summary="Pearson, Spearman, OLS regression, and ANOVA hypothesis testing")
def get_statistical_analysis(
    scope: str = Query(default="multi_country_co_recipient"),
    weights: Optional[str] = Query(default=None),
    min_indicators: int = Query(default=4, ge=1, le=14),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return dev_svc.get_statistical_analysis_payload(
        store=store,
        scope=scope,
        weights_json=weights,
        min_indicators=min_indicators,
    )


@router.get("/recommendations", summary="Evidence-based actionable recommendations with limitations")
def get_recommendations(
    scope: str = Query(default="multi_country_co_recipient"),
    weights: Optional[str] = Query(default=None),
    min_indicators: int = Query(default=4, ge=1, le=14),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return dev_svc.get_recommendations_payload(
        store=store,
        scope=scope,
        weights_json=weights,
        min_indicators=min_indicators,
    )


@router.get("/poverty-aid", summary="Module 1: Poverty headcount, GDP/GNI per capita & income level vs Aid Allocation")
def get_poverty_aid(
    scope: str = Query(default="multi_country_co_recipient"),
    region: Optional[str] = Query(default=None),
    income_level: Optional[str] = Query(default=None),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return dev_svc.get_poverty_aid_payload(store, scope=scope, region=region, income_level=income_level)


@router.get("/poverty-aid/export", summary="Export Module 1 Poverty vs Aid ranking as CSV or PDF")
def export_poverty_aid(
    scope: str = Query(default="multi_country_co_recipient"),
    format: str = Query(default="csv", pattern="^(csv|pdf)$"),
    region: Optional[str] = Query(default=None),
    income_level: Optional[str] = Query(default=None),
    store: DataStore = Depends(get_data_store),
):
    import pandas as pd
    payload = dev_svc.get_poverty_aid_payload(store, scope=scope, region=region, income_level=income_level)
    df = pd.DataFrame(payload["items"])
    if format == "csv":
        return Response(
            content=exp_svc.export_csv_bytes(df),
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="aidintel_poverty_vs_aid.csv"'},
        )
    pdf = exp_svc.export_pdf_bytes("AIDINTEL Poverty vs Aid Allocation Report", f"Scope: {scope}", df)
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="aidintel_poverty_vs_aid.pdf"'},
    )


@router.get("/health-aid", summary="Module 2: 6 WDI Healthcare indicators vs Healthcare & Total Aid Allocation")
def get_health_aid(
    scope: str = Query(default="multi_country_co_recipient"),
    region: Optional[str] = Query(default=None),
    income_level: Optional[str] = Query(default=None),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    return dev_svc.get_health_aid_payload(store, scope=scope, region=region, income_level=income_level)


@router.get("/health-aid/export", summary="Export Module 2 Healthcare vs Aid ranking as CSV or PDF")
def export_health_aid(
    scope: str = Query(default="multi_country_co_recipient"),
    format: str = Query(default="csv", pattern="^(csv|pdf)$"),
    region: Optional[str] = Query(default=None),
    income_level: Optional[str] = Query(default=None),
    store: DataStore = Depends(get_data_store),
):
    import pandas as pd
    payload = dev_svc.get_health_aid_payload(store, scope=scope, region=region, income_level=income_level)
    df = pd.DataFrame(payload["items"])
    if format == "csv":
        return Response(
            content=exp_svc.export_csv_bytes(df),
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="aidintel_health_vs_aid.csv"'},
        )
    pdf = exp_svc.export_pdf_bytes("AIDINTEL Healthcare Need vs Aid Report", f"Scope: {scope}", df)
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="aidintel_health_vs_aid.pdf"'},
    )


@router.get("/configs", summary="List saved Development Need Index weight presets")
def list_weight_configs(db: Session = Depends(get_db)) -> Dict[str, Any]:
    rows = db.query(DevelopmentIndicatorConfig).order_by(DevelopmentIndicatorConfig.updated_at.desc()).all()
    return {
        "items": [
            {
                "profile_name": r.profile_name,
                "weights": json.loads(r.weights_json),
                "min_indicators": r.min_indicators,
                "created_by": r.created_by,
                "updated_at": r.updated_at.isoformat() if r.updated_at else None,
            }
            for r in rows
        ]
    }


@router.post("/configs", summary="Save custom Need Index weight preset (Analyst/Admin RBAC)")
def save_weight_config(
    payload: WeightConfigSaveRequest,
    user: User = Depends(require_roles(["analyst", "admin"])),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    if any(v < 0 for v in payload.weights.values()) or sum(payload.weights.values()) <= 0:
        raise HTTPException(status_code=422, detail="Weights must be non-negative with positive sum.")
    existing = (
        db.query(DevelopmentIndicatorConfig)
        .filter(DevelopmentIndicatorConfig.profile_name == payload.profile_name)
        .first()
    )
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    if existing:
        existing.weights_json = json.dumps(payload.weights)
        existing.min_indicators = payload.min_indicators
        existing.created_by = user.username
        existing.updated_at = now_utc
    else:
        db.add(
            DevelopmentIndicatorConfig(
                profile_name=payload.profile_name,
                weights_json=json.dumps(payload.weights),
                min_indicators=payload.min_indicators,
                created_by=user.username,
                updated_at=now_utc,
            )
        )
    db.commit()
    record_audit(db, user.username, "DEV_CONFIG_SAVE", f"profile={payload.profile_name}")
    return {"status": "saved", "profile_name": payload.profile_name}
