"""Activity explorer and single-activity drill-down endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, Query

from backend.app.schemas.analytics import ActivityDetailResponse, ActivityListItem
from backend.app.schemas.common import PaginatedResponse
from backend.app.services import analytics_service as svc
from backend.app.services.data_store import DataStore, get_data_store

router = APIRouter(tags=["Activity Explorer"])


@router.get("/activities", response_model=PaginatedResponse[ActivityListItem], summary="Search and paginate activities")
def list_activities(
    currency: Optional[str] = Query(None),
    country: Optional[str] = Query(None),
    sector: Optional[str] = Query(None),
    donor: Optional[str] = Query(None),
    comparability_status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=200),
    store: DataStore = Depends(get_data_store),
):
    page_df, total, total_pages = svc.list_activities(
        store, currency, country, sector, donor, comparability_status, search, page, page_size
    )
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "items": svc.df_to_records(page_df),
    }


@router.get(
    "/activities/{activity_id:path}",
    response_model=ActivityDetailResponse,
    summary="Full activity drill-down (supports IATI IDs containing '/')",
)
def get_activity(activity_id: str, store: DataStore = Depends(get_data_store)):
    return svc.get_activity_detail(store, activity_id)
