"""Downloadable analytics report export routes (CSV, Excel, PDF)."""

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response

from backend.app.services.data_store import DataStore, get_data_store
from backend.app.services.export_service import (
    REPORT_META,
    build_report_dataframe,
    export_csv_bytes,
    export_pdf_bytes,
    export_xlsx_bytes,
)

router = APIRouter(prefix="/reports", tags=["Reports & Downloads"])


@router.get("/catalog")
def list_report_catalog():
    return {
        "reports": [
            {"id": k, "title": v[0], "description": v[1], "formats": ["csv", "xlsx", "pdf"]}
            for k, v in REPORT_META.items()
        ]
    }


@router.get("/export/{report_type}")
def export_report(
    report_type: str,
    format: str = Query(default="csv", pattern="^(csv|xlsx|pdf)$"),
    currency: str = Query(default="USD"),
    store: DataStore = Depends(get_data_store),
):
    title, subtitle, df = build_report_dataframe(store, report_type=report_type, currency=currency)
    fmt = format.lower()
    fname = f"aidintel_{report_type}_{currency.upper()}.{fmt}"

    if fmt == "csv":
        content = export_csv_bytes(df)
        media = "text/csv; charset=utf-8"
    elif fmt == "xlsx":
        content = export_xlsx_bytes(title, subtitle, df)
        media = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    elif fmt == "pdf":
        content = export_pdf_bytes(title, subtitle, df)
        media = "application/pdf"
    else:
        raise HTTPException(status_code=422, detail=f"Unsupported export format '{format}'.")

    return Response(
        content=content,
        media_type=media,
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )
