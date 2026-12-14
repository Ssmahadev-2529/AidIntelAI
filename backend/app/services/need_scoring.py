"""Shared zero-PySpark Development Need Indicator Catalog and Mismatch Scoring Engine.

Reused by both the PySpark batch pipeline (`src/development_need_analysis.py`) and
the lightweight cloud FastAPI runtime (`backend/app/services/development_service.py`)
so formula definitions never diverge and PySpark is not needed at API serving time.
"""

from dataclasses import asdict, dataclass
import math
from typing import Any, Dict, List, Optional

import pandas as pd


@dataclass(frozen=True)
class WdiIndicatorSpec:
    indicator_code: str
    indicator_name: str
    domain: str
    unit: str
    direction: str  # "higher_is_more_need" | "higher_is_less_need" | "denominator_only"
    default_weight: float
    rationale: str

    @property
    def col_alias(self) -> str:
        return self.indicator_code.replace(".", "_")


WDI_INDICATORS: List[WdiIndicatorSpec] = [
    WdiIndicatorSpec(
        indicator_code="SI.POV.DDAY",
        indicator_name="Poverty headcount ratio at $2.15 a day (2017 PPP) (% of population)",
        domain="poverty",
        unit="% of population",
        direction="higher_is_more_need",
        default_weight=0.20,
        rationale="Measures extreme income deprivation directly; primary poverty severity signal.",
    ),
    WdiIndicatorSpec(
        indicator_code="SH.DYN.MORT",
        indicator_name="Mortality rate, under-5 (per 1,000 live births)",
        domain="health",
        unit="per 1,000 live births",
        direction="higher_is_more_need",
        default_weight=0.08,
        rationale="Sensitive summary indicator of maternal/child healthcare access and nutrition.",
    ),
    WdiIndicatorSpec(
        indicator_code="SP.DYN.IMRT.IN",
        indicator_name="Mortality rate, infant (per 1,000 live births)",
        domain="health",
        unit="per 1,000 live births",
        direction="higher_is_more_need",
        default_weight=0.10,
        rationale="Primary neonatal and acute infant healthcare deficiency indicator.",
    ),
    WdiIndicatorSpec(
        indicator_code="SH.STA.MMRT",
        indicator_name="Maternal mortality ratio (modeled estimate, per 100,000 live births)",
        domain="health",
        unit="per 100,000 live births",
        direction="higher_is_more_need",
        default_weight=0.10,
        rationale="Measures critical obstetric and primary healthcare system gaps.",
    ),
    WdiIndicatorSpec(
        indicator_code="SP.DYN.LE00.IN",
        indicator_name="Life expectancy at birth, total (years)",
        domain="health",
        unit="years",
        direction="higher_is_less_need",
        default_weight=0.06,
        rationale="Broad population health and healthcare system outcome measure.",
    ),
    WdiIndicatorSpec(
        indicator_code="SH.XPD.CHEX.GD.ZS",
        indicator_name="Current health expenditure (% of GDP)",
        domain="health",
        unit="% of GDP",
        direction="higher_is_less_need",
        default_weight=0.05,
        rationale="Domestic healthcare financing investment relative to economic output.",
    ),
    WdiIndicatorSpec(
        indicator_code="SH.MED.PHYS.ZS",
        indicator_name="Physicians (per 1,000 people)",
        domain="health",
        unit="per 1,000 people",
        direction="higher_is_less_need",
        default_weight=0.05,
        rationale="Clinical healthcare workforce density; sparse in low-reporting years.",
    ),
    WdiIndicatorSpec(
        indicator_code="SE.SEC.ENRR",
        indicator_name="School enrollment, secondary (% gross)",
        domain="education",
        unit="% gross",
        direction="higher_is_less_need",
        default_weight=0.07,
        rationale="Captures youth human-capital transition beyond basic primary schooling.",
    ),
    WdiIndicatorSpec(
        indicator_code="SE.PRM.ENRR",
        indicator_name="School enrollment, primary (% gross)",
        domain="education",
        unit="% gross",
        direction="higher_is_less_need",
        default_weight=0.04,
        rationale="Captures foundational primary education access coverage.",
    ),
    WdiIndicatorSpec(
        indicator_code="EG.ELC.ACCS.ZS",
        indicator_name="Access to electricity (% of population)",
        domain="infrastructure",
        unit="% of population",
        direction="higher_is_less_need",
        default_weight=0.06,
        rationale="Core physical energy infrastructure prerequisite for services and growth.",
    ),
    WdiIndicatorSpec(
        indicator_code="SH.H2O.BASW.ZS",
        indicator_name="People using at least basic drinking water services (% of population)",
        domain="infrastructure",
        unit="% of population",
        direction="higher_is_less_need",
        default_weight=0.06,
        rationale="Essential WASH (water, sanitation, hygiene) basic infrastructure coverage.",
    ),
    WdiIndicatorSpec(
        indicator_code="NY.GDP.PCAP.CD",
        indicator_name="GDP per capita (current US$)",
        domain="economic",
        unit="current US$",
        direction="higher_is_less_need",
        default_weight=0.08,
        rationale="Macro-economic capacity per person; log10-transformed before need inversion.",
    ),
    WdiIndicatorSpec(
        indicator_code="NY.GNP.PCAP.CD",
        indicator_name="GNI per capita, Atlas method (current US$)",
        domain="poverty",
        unit="current US$",
        direction="higher_is_less_need",
        default_weight=0.00,
        rationale="World Bank Atlas income benchmark used alongside GDP/capita and poverty headcount (optional weight).",
    ),
    WdiIndicatorSpec(
        indicator_code="SL.UEM.TOTL.ZS",
        indicator_name="Unemployment, total (% of total labor force) (modeled ILO estimate)",
        domain="economic",
        unit="% of labor force",
        direction="higher_is_more_need",
        default_weight=0.05,
        rationale="Labor market distress and livelihoods vulnerability signal.",
    ),
    WdiIndicatorSpec(
        indicator_code="SP.POP.TOTL",
        indicator_name="Population, total",
        domain="denominator",
        unit="persons",
        direction="denominator_only",
        default_weight=0.00,
        rationale="Demographic denominator for aid per capita and aggregate GDP; excluded from Need Index weights.",
    ),
]


def get_indicator_catalog_dicts() -> List[Dict[str, Any]]:
    return [{**asdict(s), "col_alias": s.col_alias} for s in WDI_INDICATORS]


def compute_development_need_and_mismatch_scores(
    df: pd.DataFrame,
    weights: Optional[Dict[str, float]] = None,
    min_indicators: int = 4,
    direction_overrides: Optional[Dict[str, str]] = None,
) -> pd.DataFrame:
    """Compute transparent, configurable Development Need Index (0-100) and Mismatch Scores.

    Re-normalizes indicator weights proportionally across non-null indicators per country
    whenever `valid_indicators >= min_indicators`, leaving insufficient/unmapped countries NULL.
    """
    out = df.copy().reset_index(drop=True)
    specs = [s for s in WDI_INDICATORS if s.direction != "denominator_only"]
    eff_weights: Dict[str, float] = {}
    eff_directions: Dict[str, str] = {}

    for s in specs:
        c_alias = s.col_alias
        w = s.default_weight if weights is None else float(weights.get(s.indicator_code, weights.get(c_alias, 0.0)))
        if w > 0:
            eff_weights[c_alias] = w
        ov = None
        if direction_overrides:
            ov = direction_overrides.get(s.indicator_code, direction_overrides.get(c_alias))
        eff_directions[c_alias] = ov if ov in ("higher_is_more_need", "higher_is_less_need") else s.direction

    # Normalize each active indicator to [0, 100] severity (higher => greater development need)
    norm_cols: Dict[str, pd.Series] = {}
    for s in specs:
        col = s.col_alias
        if col not in out.columns:
            continue
        series = pd.to_numeric(out[col], errors="coerce")
        if col in ("NY_GDP_PCAP_CD", "NY_GNP_PCAP_CD"):
            series_t = series.where(series > 0).apply(lambda v: math.log10(v) if pd.notna(v) else float("nan"))
        else:
            series_t = series

        valid = series_t.dropna()
        if valid.empty or float(valid.max()) == float(valid.min()):
            norm_cols[col] = pd.Series(float("nan"), index=out.index)
            continue

        lo, hi = float(valid.min()), float(valid.max())
        if eff_directions[col] == "higher_is_more_need":
            norm_s = ((series_t - lo) / (hi - lo)) * 100.0
        else:
            norm_s = ((hi - series_t) / (hi - lo)) * 100.0
        norm_cols[col] = norm_s.clip(0.0, 100.0).round(2)
        out[f"{col}__need_norm"] = norm_cols[col]

    # Compute weighted Need Index + per-indicator weighted contribution points
    total_configured_w = sum(eff_weights.values())
    need_scores: List[Optional[float]] = []
    valid_counts: List[int] = []
    used_weight_shares: List[float] = []
    contrib_map: Dict[str, List[Optional[float]]] = {c: [] for c in eff_weights}

    for idx in out.index:
        avail_w = 0.0
        weighted_sum = 0.0
        cnt = 0
        row_vals: Dict[str, Optional[float]] = {}
        for col, w in eff_weights.items():
            val = norm_cols.get(col, pd.Series(float("nan"), index=out.index)).iloc[idx]
            if pd.notna(val):
                cnt += 1
                avail_w += w
                weighted_sum += w * float(val)
                row_vals[col] = float(val)
            else:
                row_vals[col] = None

        valid_counts.append(cnt)
        used_weight_shares.append(round((avail_w / total_configured_w) * 100.0, 1) if total_configured_w > 0 else 0.0)

        if cnt >= min_indicators and avail_w > 0:
            score = weighted_sum / avail_w
            need_scores.append(round(score, 2))
            for col, w in eff_weights.items():
                nv = row_vals[col]
                contrib_map[col].append(round((w / avail_w) * nv, 2) if nv is not None else None)
        else:
            need_scores.append(None)
            for col in eff_weights:
                contrib_map[col].append(None)

    out["valid_indicator_count"] = valid_counts
    out["active_weight_coverage_pct"] = used_weight_shares
    out["need_index"] = need_scores
    for col, vals in contrib_map.items():
        out[f"{col}__contrib"] = vals

    # Domain sub-indices for Sector Mismatch Mapping (0-100)
    domain_groups = {
        "health_need_score": ["SH_DYN_MORT", "SP_DYN_IMRT_IN", "SH_STA_MMRT", "SP_DYN_LE00_IN", "SH_XPD_CHEX_GD_ZS", "SH_MED_PHYS_ZS"],
        "education_need_score": ["SE_SEC_ENRR", "SE_PRM_ENRR"],
        "water_need_score": ["SH_H2O_BASW_ZS"],
        "energy_infra_need_score": ["EG_ELC_ACCS_ZS"],
        "poverty_econ_need_score": ["SI_POV_DDAY", "NY_GDP_PCAP_CD", "NY_GNP_PCAP_CD", "SL_UEM_TOTL_ZS"],
    }
    for dcol, cols in domain_groups.items():
        avail_cols = {c: norm_cols[c] for c in cols if c in norm_cols}
        if avail_cols:
            out[dcol] = pd.DataFrame(avail_cols).mean(axis=1, skipna=True).round(2)
        else:
            out[dcol] = None

    # Allocation Intensity Score (0-100): log1p(aid_per_capita_usd) scaled within multi-country co-recipient cohort
    out["allocation_intensity_score"] = None
    aid_pc = pd.to_numeric(out["aid_per_capita_usd"], errors="coerce")
    disb_usd = pd.to_numeric(out["weighted_disbursement_usd"], errors="coerce").fillna(0.0)
    wdi_ok = out["wdi_matched"].fillna(False).astype(bool)

    has_pc = aid_pc.notna() & (aid_pc >= 0) & wdi_ok
    co_mask = has_pc & (out["country_code"] != "IN") & (disb_usd > 0)
    if co_mask.sum() >= 2:
        log_pc = aid_pc.loc[co_mask].apply(lambda v: math.log1p(max(float(v), 0.0)))
        lo_pc, hi_pc = float(log_pc.min()), float(log_pc.max())
        if hi_pc > lo_pc:
            out.loc[co_mask, "allocation_intensity_score"] = (((log_pc - lo_pc) / (hi_pc - lo_pc)) * 100.0).round(2)
        else:
            out.loc[co_mask, "allocation_intensity_score"] = 50.0
    zero_aid_mask = has_pc & (out["country_code"] != "IN") & (disb_usd <= 0)
    out.loc[zero_aid_mask, "allocation_intensity_score"] = 0.0
    in_mask = has_pc & (out["country_code"] == "IN")
    out.loc[in_mask, "allocation_intensity_score"] = 100.0

    # Transparent Mismatch Score = Need Index - Allocation Intensity Score (-100 .. +100)
    out["mismatch_score"] = out.apply(
        lambda r: round(float(r["need_index"]) - float(r["allocation_intensity_score"]), 2)
        if pd.notna(r["need_index"]) and pd.notna(r["allocation_intensity_score"])
        else None,
        axis=1,
    )

    # Module 3: 5-Tier Development Needs Index (DNI) Classification
    def _classify_dni_tier(val: Any) -> str:
        if pd.isna(val):
            return "Insufficient Data"
        score = float(val)
        if score >= 80.0:
            return "Critical Development Need"
        if score >= 60.0:
            return "High Development Need"
        if score >= 40.0:
            return "Moderate Development Need"
        if score >= 20.0:
            return "Low Development Need"
        return "Very Low Development Need"

    out["dni_tier"] = out["need_index"].apply(_classify_dni_tier)

    # Module 4: Aid Alignment Score (0-100: 100 = tight alignment between Need & Aid Intensity)
    out["aid_alignment_score"] = out.apply(
        lambda r: round(max(0.0, 100.0 - abs(float(r["need_index"]) - float(r["allocation_intensity_score"]))), 2)
        if pd.notna(r["need_index"]) and pd.notna(r["allocation_intensity_score"])
        else None,
        axis=1,
    )

    def _classify_quadrant(r: pd.Series) -> str:
        ni, ai = r.get("need_index"), r.get("allocation_intensity_score")
        if pd.isna(ni) or pd.isna(ai):
            return "Insufficient Data"
        if float(ni) >= 50.0 and float(ai) < 50.0:
            return "High need + low funding"
        if float(ni) >= 50.0 and float(ai) >= 50.0:
            return "High need + adequate funding"
        if float(ni) < 50.0 and float(ai) >= 50.0:
            return "Low need + high funding"
        return "Low need + low funding"

    out["alignment_quadrant"] = out.apply(_classify_quadrant, axis=1)

    def _classify(r: pd.Series) -> str:
        ni, ai, ms = r.get("need_index"), r.get("allocation_intensity_score"), r.get("mismatch_score")
        if pd.isna(ni) or pd.isna(ai) or pd.isna(ms):
            return "INSUFFICIENT_DATA"
        if r.get("country_code") == "IN":
            return "DATASET_ANCHOR_PORTFOLIO"
        if float(ni) >= 50.0 and float(ms) >= 20.0:
            return "HIGH_NEED_LOW_AID_IN_PORTFOLIO"
        if float(ni) < 50.0 and float(ms) <= -20.0:
            return "LOW_NEED_HIGH_AID_IN_PORTFOLIO"
        if float(ni) >= 50.0 and float(ai) >= 50.0:
            return "HIGH_NEED_HIGH_AID"
        return "BALANCED_OR_LOW_EXPOSURE"

    out["mismatch_category"] = out.apply(_classify, axis=1)
    return out
