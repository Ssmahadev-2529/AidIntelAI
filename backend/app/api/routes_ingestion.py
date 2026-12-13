"""Automated non-destructive IATI data ingestion endpoints."""

import io
from typing import Any, Dict, List

import pandas as pd
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.app.core.database import User, get_db
from backend.app.core.security import record_audit, require_roles
from backend.app.services.data_store import DataStore, get_data_store
from ingestion.iati.pipeline import list_ingestion_history, run_incremental_ingestion

router = APIRouter(prefix="/ingestion", tags=["Automated Ingestion"])


@router.get("/history")
def ingestion_history() -> Dict[str, Any]:
    items: List[Dict[str, Any]] = list_ingestion_history()
    return {"total_runs": len(items), "runs": items}


@router.post("/stage-csv")
async def stage_incremental_csv(
    dataset_type: str = Form(..., description="activity | budgets | transactions"),
    file: UploadFile = File(...),
    current_user: User = Depends(require_roles(["analyst", "admin"])),
    db: Session = Depends(get_db),
    store: DataStore = Depends(get_data_store),
) -> Dict[str, Any]:
    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded CSV file is empty.")
    try:
        df = pd.read_csv(io.BytesIO(raw_bytes))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse CSV: {exc}") from exc

    try:
        report = run_incremental_ingestion(
            incoming_df=df,
            dataset_type=dataset_type,
            store=store,
            source_label=file.filename or "uploaded.csv",
        )
        record_audit(db, current_user.username, "INGESTION_STAGE", f"type={dataset_type} run={report['run_id']}")
        report["requires_pipeline_reprocess"] = True
        report["staging_note"] = (
            "Snapshot staged non-destructively under ingestion_snapshots/. Run `python -m src.main` to rebuild "
            "processed/ Parquet analytics with staged increments."
        )
        return report
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
