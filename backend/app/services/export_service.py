"""Report generation service exporting verified analytics to CSV, Excel (.xlsx), and PDF."""

import datetime
import io
from typing import Tuple

import openpyxl
from openpyxl.styles import Font, PatternFill
import pandas as pd
from fastapi import HTTPException
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from backend.app.services import analytics_service as svc
from backend.app.services.data_store import DataStore

REPORT_META = {
    "countries": ("Country Funding Report", "Country-wise percentage-weighted budgets & net disbursements"),
    "donors": ("Donor Contribution Report", "Reporting organization budgets, disbursements, reversals & utilization"),
    "sectors": ("Sector Funding Report", "OECD DAC sector weighted budgets and disbursements"),
    "utilization": ("Budget Utilization Report", "Comparable 2015-2026 activity budget utilization & funding gaps"),
    "root-causes": ("Root-Cause Investigation Report", "Verified empirical variance findings & limitations"),
    "data-quality": ("Data Quality & Transparency Report", "PySpark cleaning, join coverage & financial reconciliation audit"),
}


def build_report_dataframe(
    store: DataStore,
    report_type: str,
    currency: str = "USD",
) -> Tuple[str, str, pd.DataFrame]:
    rtype = report_type.strip().lower()
    if rtype not in REPORT_META:
        raise HTTPException(
            status_code=422,
            detail=f"Unknown report_type '{report_type}'. Expected one of {sorted(REPORT_META)}",
        )
    ccy = svc.validate_currency(store, currency)
    title, subtitle = REPORT_META[rtype]

    if rtype == "countries":
        res = svc.get_countries(store, currency=ccy, page=1, page_size=500)
        df = pd.DataFrame(res["items"])
    elif rtype == "donors":
        df, _, _ = svc.get_donors(store, currency=ccy, page=1, page_size=500)
    elif rtype == "sectors":
        df, _, _ = svc.get_sectors(store, currency=ccy, page=1, page_size=500)
    elif rtype == "utilization":
        res = svc.get_funding_gaps(store, currency=ccy, sort_by="abs_gap", page=1, page_size=500)
        df = pd.DataFrame(res["items"])
    elif rtype == "root-causes":
        rc = svc.get_root_causes(store, currency=ccy)
        df = pd.DataFrame(rc["findings"])
    else:  # data-quality
        dq = svc.get_data_quality(store)
        rows = []
        for section, payload in dq.items():
            if isinstance(payload, dict):
                for k, v in payload.items():
                    rows.append({"audit_section": section, "metric_or_dataset": str(k), "details": str(v)[:400]})
        df = pd.DataFrame(rows)

    return f"{title} ({ccy})", subtitle, df


def export_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8-sig")


def export_xlsx_bytes(title: str, subtitle: str, df: pd.DataFrame) -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Report Data"

    header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=10)

    cols = list(df.columns)
    ws.append(cols)
    for col_idx in range(1, len(cols) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font

    for row in df.itertuples(index=False, name=None):
        ws.append([None if pd.isna(v) else v for v in row])

    for idx, col_name in enumerate(cols, start=1):
        max_len = max([len(str(col_name))] + [len(str(v)[:40]) for v in df[col_name].head(50)])
        ws.column_dimensions[openpyxl.utils.get_column_letter(idx)].width = min(max(max_len + 4, 12), 46)

    meta_ws = wb.create_sheet(title="Metadata")
    meta_ws.append(["Field", "Value"])
    meta_ws.append(["Report Title", title])
    meta_ws.append(["Description", subtitle])
    meta_ws.append(["Generated UTC", datetime.datetime.now(datetime.timezone.utc).isoformat()])
    meta_ws.append(["Rows Exported", int(len(df))])
    meta_ws.append(["Source", "AIDINTEL / BDA-495 Verified IATI Parquet Analytics"])

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def export_pdf_bytes(title: str, subtitle: str, df: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(letter), leftMargin=24, rightMargin=24, topMargin=28, bottomMargin=28)
    styles = getSampleStyleSheet()
    elements = [
        Paragraph(f"<b>{title}</b>", styles["Title"]),
        Paragraph(
            f"{subtitle} · Generated {datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            styles["Normal"],
        ),
        Spacer(1, 12),
    ]

    if df.empty:
        elements.append(Paragraph("No records matched the selected filters.", styles["Normal"]))
    else:
        sub_cols = list(df.columns[:7])
        sub_df = df[sub_cols].head(40)
        table_data = [[str(c) for c in sub_cols]]
        for row in sub_df.itertuples(index=False, name=None):
            table_data.append([str(v)[:34] if v is not None and not pd.isna(v) else "—" for v in row])

        tbl = Table(table_data, repeatRows=1)
        tbl.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ])
        )
        elements.append(tbl)
        if len(df) > 40 or len(df.columns) > 7:
            elements.append(Spacer(1, 8))
            elements.append(
                Paragraph(
                    f"Note: PDF preview shows first {min(len(df), 40)} of {len(df)} rows and up to 7 columns. Download CSV/Excel for complete tables.",
                    styles["Italic"],
                )
            )

    doc.build(elements)
    return buf.getvalue()
