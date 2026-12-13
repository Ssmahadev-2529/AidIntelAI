"""Phase 9: Interactive Streamlit + Plotly Dashboard for BDA-495 IATI Development Aid Analysis."""

import glob
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE_DIR = Path(r"D:\Myprojects\BDA495")
PROCESSED_DIR = BASE_DIR / "processed"
OUTPUT_DIR = BASE_DIR / "output"
REPORTS_DIR = BASE_DIR / "reports"

st.set_page_config(
    page_title="BDA-495 | IATI Development Aid Flow & Root-Cause Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner="Loading processed Parquet datasets...")
def load_parquet_dir(rel_path: str) -> pd.DataFrame:
    """Read partitioned Parquet files from processed/ or output/ into a compact DataFrame."""
    folder = BASE_DIR / rel_path
    files = sorted(glob.glob(str(folder / "*.parquet")))
    if not files:
        return pd.DataFrame()
    return pd.read_parquet(files)


@st.cache_data
def load_json_report(filename: str) -> dict:
    p = REPORTS_DIR / filename
    if not p.exists():
        return {}
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def fmt_money(val: float, ccy: str) -> str:
    if pd.isna(val):
        return "N/A"
    abs_v = abs(val)
    if abs_v >= 1e9:
        return f"{ccy} {val / 1e9:,.2f}B"
    if abs_v >= 1e6:
        return f"{ccy} {val / 1e6:,.2f}M"
    if abs_v >= 1e3:
        return f"{ccy} {val / 1e3:,.1f}K"
    return f"{ccy} {val:,.2f}"


def main() -> None:
    st.title("BDA-495: PySpark-Based Root-Cause Analysis of Development Aid Flows")
    st.caption(
        "Source: Real-world IATI Datastore Datasets (`Activity.csv`, `Budgets.csv`, `Transactions.csv`) | "
        "All metrics computed from PySpark-processed Parquet tables under `D:\\Myprojects\\BDA495\\processed` and `output`."
    )

    act_sum = load_parquet_dir("processed/integrated/activity_currency_summary")
    fact_cy = load_parquet_dir("processed/integrated/activity_currency_year_fact")
    act_sec = load_parquet_dir("processed/clean/activity_sectors")
    act_ctry = load_parquet_dir("processed/clean/activity_countries")

    if act_sum.empty or fact_cy.empty:
        st.error(
            "Processed datasets not found. Run `python -m src.main` from `D:\\Myprojects\\BDA495` first."
        )
        return

    # --- Sidebar Filters ---
    st.sidebar.header("Analytical Filters")

    currencies = (
        act_sum.groupby("currency")["aligned_budget_2015_2026"]
        .sum()
        .sort_values(ascending=False)
        .index.tolist()
    )
    default_ccy_idx = currencies.index("USD") if "USD" in currencies else 0
    selected_ccy = st.sidebar.selectbox(
        "Currency (Native — Never Mixed)",
        options=currencies,
        index=default_ccy_idx,
        help="Currencies are kept strictly separate because no FX rates exist in the source IATI files.",
    )

    ccy_sum = act_sum[act_sum["currency"] == selected_ccy].copy()
    ccy_fact = fact_cy[fact_cy["currency"] == selected_ccy].copy()

    # Country filter (from normalized activity_countries bridge)
    avail_countries = sorted(
        act_ctry[act_ctry["iati_identifier"].isin(ccy_sum["iati_identifier"])]["country_code"]
        .dropna()
        .unique()
        .tolist()
    )
    selected_countries = st.sidebar.multiselect(
        "Recipient Country",
        options=avail_countries,
        default=[],
        help="Leave empty for all activities; select countries (e.g., IN) to filter via normalized country participation.",
    )

    # Sector filter
    avail_sectors = sorted(
        ccy_sum["primary_sector_name"].dropna().unique().tolist()
    )
    selected_sectors = st.sidebar.multiselect(
        "Primary Sector",
        options=avail_sectors,
        default=[],
    )

    # Donor filter
    avail_donors = sorted(
        ccy_sum["reporting_org_name"].dropna().unique().tolist()
    )
    selected_donors = st.sidebar.multiselect(
        "Donor / Reporting Organization",
        options=avail_donors,
        default=[],
    )

    # Year range filter
    min_yr = int(ccy_fact["year"].min())
    max_yr = int(ccy_fact["year"].max())
    default_yr_low = max(min_yr, 2015)
    default_yr_high = min(max_yr, 2026)
    yr_range = st.sidebar.slider(
        "Year Range",
        min_value=min_yr,
        max_value=max_yr,
        value=(default_yr_low, default_yr_high),
    )

    # Activity search filter
    activity_query = st.sidebar.text_input(
        "Activity Filter (IATI ID or Title contains)",
        value="",
    ).strip()

    # Apply filters to activity IDs
    filtered_ids = set(ccy_sum["iati_identifier"].unique())
    if selected_countries:
        ctry_ids = set(act_ctry[act_ctry["country_code"].isin(selected_countries)]["iati_identifier"])
        filtered_ids &= ctry_ids
    if selected_sectors:
        sec_ids = set(ccy_sum[ccy_sum["primary_sector_name"].isin(selected_sectors)]["iati_identifier"])
        filtered_ids &= sec_ids
    if selected_donors:
        don_ids = set(ccy_sum[ccy_sum["reporting_org_name"].isin(selected_donors)]["iati_identifier"])
        filtered_ids &= don_ids
    if activity_query:
        q = activity_query.lower()
        match_mask = (
            ccy_sum["iati_identifier"].str.lower().str.contains(q, na=False)
            | ccy_sum["title_narrative"].str.lower().str.contains(q, na=False)
        )
        filtered_ids &= set(ccy_sum[match_mask]["iati_identifier"])

    f_sum = ccy_sum[ccy_sum["iati_identifier"].isin(filtered_ids)].copy()
    f_fact = ccy_fact[
        (ccy_fact["iati_identifier"].isin(filtered_ids))
        & (ccy_fact["year"] >= yr_range[0])
        & (ccy_fact["year"] <= yr_range[1])
    ].copy()

    # Recompute year-filtered activity totals for comparable vs total views
    yr_act = (
        f_fact.groupby("iati_identifier", as_index=False)
        .agg(
            yr_effective_budget=("effective_budget_amount", "sum"),
            yr_net_disbursement=("net_disbursement_amount", "sum"),
            yr_gross_disbursement=("gross_disbursement_amount", "sum"),
            yr_reversal_amount=("reversal_amount", "sum"),
            yr_tx_count=("tx_count", "sum"),
            yr_budget_rows=("effective_budget_rows", "sum"),
        )
    )
    meta_cols = [
        "iati_identifier",
        "title_narrative",
        "reporting_org_ref",
        "reporting_org_name",
        "activity_status_code",
        "activity_status_name",
        "recipient_country_code",
        "is_multi_country",
        "in_country_pct",
        "in_country_weight",
        "primary_sector_code",
        "primary_sector_name",
        "start_delay_days",
        "end_delay_days",
        "comparability_status",
        "aligned_budget_2015_2026",
        "net_disbursement_2015_2026",
        "aligned_funding_gap",
        "aligned_utilization_pct",
    ]
    f_yr_act = yr_act.merge(f_sum[meta_cols], on="iati_identifier", how="inner")

    # Enforce 2015-2026 intersection for comparable Budget vs Disbursement metrics
    comp_low = max(yr_range[0], 2015)
    comp_high = min(yr_range[1], 2026)
    if comp_low <= comp_high:
        comp_fact = f_fact[(f_fact["year"] >= comp_low) & (f_fact["year"] <= comp_high)]
        comp_yr_act = (
            comp_fact.groupby("iati_identifier", as_index=False)
            .agg(
                comp_budget=("effective_budget_amount", "sum"),
                comp_disbursement=("net_disbursement_amount", "sum"),
            )
            .merge(f_sum[meta_cols], on="iati_identifier", how="inner")
        )
        comp_df = comp_yr_act[comp_yr_act["comp_budget"] > 0].copy()
        comp_df["yr_effective_budget"] = comp_df["comp_budget"]
        comp_df["yr_net_disbursement"] = comp_df["comp_disbursement"]
        comp_df["yr_gap"] = comp_df["comp_budget"] - comp_df["comp_disbursement"]
        comp_df["yr_util_pct"] = (comp_df["comp_disbursement"] / comp_df["comp_budget"]) * 100.0
    else:
        comp_df = f_yr_act.iloc[0:0].copy()
        comp_df["yr_gap"] = pd.Series(dtype="float64")
        comp_df["yr_util_pct"] = pd.Series(dtype="float64")

    unbud_df = f_yr_act[
        (~f_yr_act["iati_identifier"].isin(set(comp_df["iati_identifier"])))
        & (f_yr_act["yr_tx_count"] > 0)
    ].copy()

    st.sidebar.markdown("---")
    st.sidebar.metric("Filtered Activities", f"{len(f_yr_act):,}")
    st.sidebar.metric("Comparable (Budget > 0)", f"{len(comp_df):,}")
    st.sidebar.metric("Unbudgeted Tx Activities", f"{len(unbud_df):,}")

    tabs = st.tabs([
        "1. Executive Summary",
        "2. Country-wise Funding",
        "3. Sector-wise Funding",
        "4. Donor Contributions",
        "5. Budget vs Disbursement",
        "6. Funding Gap Analysis",
        "7. Yearly Trends",
        "8. Root-Cause Investigation",
        "9. Data Quality Report",
    ])

    # === 1. EXECUTIVE SUMMARY ===
    with tabs[0]:
        st.subheader(f"Executive Summary ({selected_ccy} | Years {yr_range[0]}–{yr_range[1]})")

        tot_bud = float(f_yr_act["yr_effective_budget"].sum())
        tot_net_tx = float(f_yr_act["yr_net_disbursement"].sum())
        comp_bud = float(comp_df["yr_effective_budget"].sum())
        comp_tx = float(comp_df["yr_net_disbursement"].sum())
        comp_gap = comp_bud - comp_tx
        comp_util = (comp_tx / comp_bud * 100.0) if comp_bud > 0 else 0.0
        unbud_tx = float(unbud_df["yr_net_disbursement"].sum())

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Effective Budget (Selected)", fmt_money(tot_bud, selected_ccy))
        c2.metric("Total Net Disbursements", fmt_money(tot_net_tx, selected_ccy))
        c3.metric("Comparable Budget", fmt_money(comp_bud, selected_ccy), help=f"Strictly aligned {comp_low}–{comp_high} overlap")
        c4.metric("Comparable Funding Gap", fmt_money(comp_gap, selected_ccy))
        c5.metric("Comparable Utilization", f"{comp_util:.2f}%")

        tot_gross_tx = float(f_yr_act["yr_gross_disbursement"].sum())
        tot_rev_tx = float(f_yr_act["yr_reversal_amount"].sum())

        if yr_range[0] < 2015 or yr_range[1] > 2026:
            st.warning(
                f"Selected year range ({yr_range[0]}–{yr_range[1]}) extends outside `Transactions.csv` coverage (2015–2026). "
                f"Comparable Budget, Gap, and Utilization are restricted to the **{comp_low}–{comp_high}** overlap to prevent reporting-period bias."
            )

        st.info(
            f"**Scope & Reversal Summary ({selected_ccy}, {yr_range[0]}–{yr_range[1]})**: "
            f"Net disbursements (**{fmt_money(tot_net_tx, selected_ccy)}**) = Gross (**{fmt_money(tot_gross_tx, selected_ccy)}**) "
            f"+ Reversals (**{fmt_money(tot_rev_tx, selected_ccy)}**). "
            f"**{fmt_money(comp_tx, selected_ccy)}** occurred on **{len(comp_df):,}** comparable budgeted activities, "
            f"while **{fmt_money(unbud_tx, selected_ccy)}** occurred on **{len(unbud_df):,}** unbudgeted / zero-aligned-budget activities."
        )

        if f_yr_act.empty:
            st.info("No activities match the current filter selection.")
        else:
            status_mix = (
                f_yr_act.groupby("activity_status_name", as_index=False)
                .agg(
                    activities=("iati_identifier", "count"),
                    budget=("yr_effective_budget", "sum"),
                    disbursement=("yr_net_disbursement", "sum"),
                )
                .sort_values("budget", ascending=False)
            )
            fig_stat = px.bar(
                status_mix,
                x="activity_status_name",
                y=["budget", "disbursement"],
                barmode="group",
                title=f"Budget vs Disbursement by Activity Status ({selected_ccy})",
                labels={"value": selected_ccy, "activity_status_name": "Activity Status"},
            )
            st.plotly_chart(fig_stat, width='stretch')

        ccy_overview = load_parquet_dir("output/utilization/utilization_overall_by_currency")
        if not ccy_overview.empty:
            st.markdown("**All-Currency Portfolio Overview (Aligned 2015–2026)**")
            st.dataframe(
                ccy_overview,
                width='stretch',
                hide_index=True,
                column_config={
                    "comparable_budget_2015_2026": st.column_config.NumberColumn("Comparable Budget", format="%,.2f"),
                    "comparable_disbursement_2015_2026": st.column_config.NumberColumn("Comparable Disbursement", format="%,.2f"),
                    "comparable_funding_gap": st.column_config.NumberColumn("Funding Gap", format="%,.2f"),
                    "comparable_utilization_pct": st.column_config.NumberColumn("Utilization %", format="%.2f%%"),
                    "unbudgeted_disbursement_2015_2026": st.column_config.NumberColumn("Unbudgeted Disbursement", format="%,.2f"),
                    "out_of_window_budget_all_activities": st.column_config.NumberColumn("Out-of-Window Budget", format="%,.2f"),
                },
            )

    # === 2. COUNTRY-WISE FUNDING ===
    with tabs[1]:
        st.subheader(f"Country-wise Funding Attribution ({selected_ccy}, {yr_range[0]}–{yr_range[1]})")
        st.caption(
            "Multi-country projects are proportionally weighted using `recipient_country_percentage` so totals are conserved without double counting."
        )
        ctry_joined = f_yr_act.merge(act_ctry, on="iati_identifier", how="inner")
        if selected_countries:
            ctry_joined = ctry_joined[ctry_joined["country_code"].isin(selected_countries)]
        ctry_agg = (
            ctry_joined.assign(
                w_budget=lambda d: d["yr_effective_budget"] * d["country_weight"],
                w_tx=lambda d: d["yr_net_disbursement"] * d["country_weight"],
            )
            .groupby("country_code", as_index=False)
            .agg(
                activities=("iati_identifier", "nunique"),
                weighted_budget=("w_budget", "sum"),
                weighted_disbursement=("w_tx", "sum"),
            )
            .sort_values("weighted_budget", ascending=False)
        )
        top_ctry = ctry_agg.head(20)
        if top_ctry.empty:
            st.info("No country records match the current filter selection.")
        else:
            fig_ctry = px.bar(
                top_ctry,
                x="country_code",
                y=["weighted_budget", "weighted_disbursement"],
                barmode="group",
                title=f"Top 20 Recipient Countries by Weighted Funding ({selected_ccy})",
                labels={"value": selected_ccy, "country_code": "Country (ISO-2)"},
            )
            st.plotly_chart(fig_ctry, width='stretch')

            mc_split = (
                f_yr_act.assign(
                    scope=lambda d: d["is_multi_country"].map({False: "India-Only (100% IN)", True: "Multi-Country (Includes IN)"})
                )
                .groupby("scope", as_index=False)
                .agg(
                    activities=("iati_identifier", "count"),
                    gross_budget=("yr_effective_budget", "sum"),
                    gross_disbursement=("yr_net_disbursement", "sum"),
                    india_weighted_budget=("yr_effective_budget", lambda s: (s * f_yr_act.loc[s.index, "in_country_weight"]).sum()),
                    india_weighted_tx=("yr_net_disbursement", lambda s: (s * f_yr_act.loc[s.index, "in_country_weight"]).sum()),
                )
            )
            st.dataframe(mc_split, width='stretch', hide_index=True)

    # === 3. SECTOR-WISE FUNDING ===
    with tabs[2]:
        st.subheader(f"Sector-wise Funding (Weighted DAC Sectors, {selected_ccy})")
        st.caption(
            "Filtered to primary OECD DAC vocabulary (`1`) per activity and normalized by `sector_percentage` to avoid cross-vocabulary double counting."
        )
        sec_joined = f_yr_act.merge(act_sec, on="iati_identifier", how="inner")
        sec_agg = (
            sec_joined.assign(
                w_budget=lambda d: d["yr_effective_budget"] * d["sector_weight"],
                w_tx=lambda d: d["yr_net_disbursement"] * d["sector_weight"],
            )
            .groupby(["sector_code", "sector_name"], as_index=False)
            .agg(
                activities=("iati_identifier", "nunique"),
                weighted_budget=("w_budget", "sum"),
                weighted_disbursement=("w_tx", "sum"),
            )
            .sort_values("weighted_budget", ascending=False)
        )
        top_sec = sec_agg.head(15).copy()
        if top_sec.empty:
            st.info("No sector records match the current filter selection.")
        else:
            top_sec["sector_label"] = top_sec["sector_code"].astype(str) + " — " + top_sec["sector_name"].astype(str)
            fig_sec = px.bar(
                top_sec,
                y="sector_label",
                x=["weighted_budget", "weighted_disbursement"],
                orientation="h",
                barmode="group",
                title=f"Top 15 Sectors by Weighted Budget & Disbursement ({selected_ccy})",
                labels={"value": selected_ccy, "sector_label": "Sector (Code — Name)"},
            )
            fig_sec.update_layout(yaxis={"categoryorder": "total ascending"}, height=520)
            st.plotly_chart(fig_sec, width='stretch')
            st.dataframe(sec_agg.head(50), width='stretch', hide_index=True)

    # === 4. DONOR CONTRIBUTIONS ===
    with tabs[3]:
        st.subheader(f"Donor Contributions ({selected_ccy}, {yr_range[0]}–{yr_range[1]})")
        don_agg = (
            f_yr_act.groupby(["reporting_org_ref", "reporting_org_name"], as_index=False)
            .agg(
                activities=("iati_identifier", "count"),
                effective_budget=("yr_effective_budget", "sum"),
                gross_disbursement=("yr_gross_disbursement", "sum"),
                reversal_amount=("yr_reversal_amount", "sum"),
                net_disbursement=("yr_net_disbursement", "sum"),
            )
            .sort_values("net_disbursement", ascending=False)
        )
        top_don = don_agg.head(15)
        if top_don.empty:
            st.info("No donor records match the current filter selection.")
        else:
            fig_don = px.bar(
                top_don,
                y="reporting_org_name",
                x=["effective_budget", "net_disbursement"],
                orientation="h",
                barmode="group",
                title=f"Top 15 Donors by Net Disbursement & Effective Budget ({selected_ccy})",
                labels={"value": selected_ccy, "reporting_org_name": "Donor"},
            )
            fig_don.update_layout(yaxis={"categoryorder": "total ascending"}, height=520)
            st.plotly_chart(fig_don, width='stretch')
            st.dataframe(don_agg, width='stretch', hide_index=True)

    # === 5. BUDGET VS DISBURSEMENT ===
    with tabs[4]:
        st.subheader(f"Comparable Budget vs Disbursement ({selected_ccy}, {yr_range[0]}–{yr_range[1]})")
        if comp_df.empty:
            st.warning("No comparable budgeted activities match the current filters.")
        else:
            don_comp = (
                comp_df.groupby("reporting_org_name", as_index=False)
                .agg(
                    activities=("iati_identifier", "count"),
                    budget=("yr_effective_budget", "sum"),
                    disbursement=("yr_net_disbursement", "sum"),
                    gap=("yr_gap", "sum"),
                )
                .assign(utilization_pct=lambda d: (d["disbursement"] / d["budget"]) * 100.0)
                .sort_values("budget", ascending=False)
            )
            use_log = st.checkbox("Use Log Scale on Donor Scatter (Recommended for multi-scale donors)", value=True)
            plot_df = don_comp.head(30).copy()
            if use_log:
                plot_df = plot_df[(plot_df["budget"] > 0) & (plot_df["disbursement"] > 0)]
            fig_sc = px.scatter(
                plot_df,
                x="budget",
                y="disbursement",
                size="activities",
                color="utilization_pct",
                hover_name="reporting_org_name",
                color_continuous_scale="Tealrose",
                log_x=use_log,
                log_y=use_log,
                title=f"Donor Comparable Budget vs Disbursement ({selected_ccy})",
                labels={"budget": f"Effective Budget ({selected_ccy})", "disbursement": f"Net Disbursement ({selected_ccy})"},
            )
            if not plot_df.empty:
                min_ax = max(1.0, min(plot_df["budget"].min(), plot_df["disbursement"].min())) if use_log else 0.0
                max_axis = max(plot_df["budget"].max(), plot_df["disbursement"].max())
                fig_sc.add_trace(
                    go.Scatter(x=[min_ax, max_axis], y=[min_ax, max_axis], mode="lines", name="100% Utilization Line", line=dict(dash="dash", color="gray"))
                )
            fig_sc.update_layout(height=480)
            st.plotly_chart(fig_sc, width='stretch')

            st.markdown("**Top Comparable Projects (Budget vs Disbursement)**")
            st.dataframe(
                comp_df.sort_values("yr_effective_budget", ascending=False)[
                    [
                        "iati_identifier",
                        "title_narrative",
                        "reporting_org_name",
                        "activity_status_name",
                        "primary_sector_name",
                        "yr_effective_budget",
                        "yr_net_disbursement",
                        "yr_gap",
                        "yr_util_pct",
                    ]
                ].head(100),
                width='stretch',
                hide_index=True,
            )

    # === 6. FUNDING GAP ANALYSIS ===
    with tabs[5]:
        st.subheader(f"Funding Gap & Utilization Outliers ({selected_ccy}, {yr_range[0]}–{yr_range[1]})")
        if comp_df.empty:
            st.warning("No comparable activities for funding gap calculation under current filters.")
        else:
            top_under = comp_df.sort_values("yr_gap", ascending=False).head(15)
            top_over = comp_df.sort_values("yr_gap", ascending=True).head(15)
            col_u, col_o = st.columns(2)
            with col_u:
                fig_u = px.bar(
                    top_under,
                    y="iati_identifier",
                    x="yr_gap",
                    orientation="h",
                    hover_data=["title_narrative", "reporting_org_name", "yr_util_pct"],
                    title="Top 15 Positive Gaps (Under-Disbursed Budget)",
                    labels={"yr_gap": f"Gap ({selected_ccy})"},
                    color_discrete_sequence=["#d95f02"],
                )
                fig_u.update_layout(yaxis={"categoryorder": "total ascending"})
                st.plotly_chart(fig_u, width='stretch')
            with col_o:
                fig_o = px.bar(
                    top_over,
                    y="iati_identifier",
                    x="yr_gap",
                    orientation="h",
                    hover_data=["title_narrative", "reporting_org_name", "yr_util_pct"],
                    title="Top 15 Negative Gaps (Disbursement > Budget)",
                    labels={"yr_gap": f"Gap ({selected_ccy})"},
                    color_discrete_sequence=["#1b9e77"],
                )
                fig_o.update_layout(yaxis={"categoryorder": "total descending"})
                st.plotly_chart(fig_o, width='stretch')

            unusual_df = load_parquet_dir("output/utilization/unusual_funding_patterns")
            if not unusual_df.empty:
                u_ccy = unusual_df[
                    (unusual_df["currency"] == selected_ccy)
                    & (unusual_df["iati_identifier"].isin(filtered_ids))
                ]
                st.markdown("**Flagged Unusual Funding Patterns (Pre-computed PySpark Audit)**")
                st.dataframe(u_ccy.head(100), width='stretch', hide_index=True)

    # === 7. YEARLY TRENDS ===
    with tabs[6]:
        st.subheader(f"Yearly Budget vs Disbursement Trends ({selected_ccy}, {yr_range[0]}–{yr_range[1]})")
        yr_series = (
            f_fact.groupby("year", as_index=False)
            .agg(
                effective_budget=("effective_budget_amount", "sum"),
                original_budget=("original_budget_amount", "sum"),
                revised_budget=("revised_budget_amount", "sum"),
                net_disbursement=("net_disbursement_amount", "sum"),
                gross_disbursement=("gross_disbursement_amount", "sum"),
                reversal_amount=("reversal_amount", "sum"),
                active_projects=("iati_identifier", "nunique"),
            )
            .sort_values("year")
        )
        if yr_series.empty:
            st.info("No yearly records match the current filter selection.")
        else:
            fig_yr = go.Figure()
            fig_yr.add_trace(
                go.Bar(x=yr_series["year"], y=yr_series["effective_budget"], name="Effective Budget", marker_color="#3b82f6")
            )
            fig_yr.add_trace(
                go.Scatter(
                    x=yr_series["year"],
                    y=yr_series["net_disbursement"],
                    name="Net Disbursement",
                    mode="lines+markers",
                    line=dict(color="#10b981", width=3),
                )
            )
            fig_yr.update_layout(
                title=f"Annual Effective Budget vs Net Disbursement ({selected_ccy})",
                xaxis_title="Year",
                yaxis_title=selected_ccy,
                barmode="group",
            )
            st.plotly_chart(fig_yr, width='stretch')

            fig_rev_yr = px.bar(
                yr_series,
                x="year",
                y=["original_budget", "revised_budget"],
                barmode="group",
                title=f"Original vs Revised Reported Budgets by Year ({selected_ccy})",
                labels={"value": selected_ccy, "year": "Year"},
            )
            st.plotly_chart(fig_rev_yr, width='stretch')
            st.dataframe(yr_series, width='stretch', hide_index=True)

    # === 8. ROOT-CAUSE INVESTIGATION ===
    with tabs[7]:
        st.subheader("Root-Cause Investigation: Evidence-Based Drivers of Funding Differences")
        st.caption(
            "Distinguishes observed structural/temporal/reporting facts from candidate operational explanations."
        )

        rc_period = load_parquet_dir("output/root_cause/rc_period_mismatch")
        rc_unbud = load_parquet_dir("output/root_cause/rc_unbudgeted_donors")
        rc_delays = load_parquet_dir("output/root_cause/rc_schedule_delays")
        rc_rev = load_parquet_dir("output/root_cause/rc_budget_revisions")
        rc_status = load_parquet_dir("output/root_cause/rc_activity_status")
        rc_rev_don = load_parquet_dir("output/root_cause/rc_reversals_by_donor")

        # Dynamic review-panel explanation cards (computed strictly from output tables)
        with st.expander("Key Root-Cause Findings Explained (What Happened, Evidence, Explanation, Limitations)", expanded=True):
            p_row = rc_period[rc_period["currency"] == selected_ccy] if not rc_period.empty else pd.DataFrame()
            r_row = rc_rev[rc_rev["currency"] == selected_ccy] if not rc_rev.empty else pd.DataFrame()
            u_sub = rc_unbud[rc_unbud["currency"] == selected_ccy] if not rc_unbud.empty else pd.DataFrame()
            if not u_sub.empty:
                u_tot = float(u_sub["net_disbursement_2015_2026"].sum())
                u_acts = int(u_sub["activity_count"].sum())
                st.markdown(
                    f"- **1. Unbudgeted Donor Flows ({selected_ccy})**: **{u_acts:,}** activity-currency entries disbursed "
                    f"**{fmt_money(u_tot, selected_ccy)}** without matching 2015–2026 budgets. "
                    f"*Explanation*: Several publishers omit IATI `<budget>` elements while reporting transactions. "
                    f"*Safe Conclusion*: Confirmed reporting asymmetry; not evidence of irregularity."
                )
            if not r_row.empty:
                rr = r_row.iloc[0]
                st.markdown(
                    f"- **2. Original vs Revised Budget Shifts ({selected_ccy})**: Across **{int(rr['activities_with_revisions']):,}** "
                    f"paired activities, Original = **{fmt_money(float(rr['sum_original_budget']), selected_ccy)}** vs Revised = "
                    f"**{fmt_money(float(rr['sum_revised_budget']), selected_ccy)}** ({float(rr['net_revision_pct']):+.2f}%). "
                    f"*Explanation*: Downward revisions lower baseline denominators while disbursements track original commitments."
                )
            if not p_row.empty:
                pr = p_row.iloc[0]
                st.markdown(
                    f"- **3. Reporting-Period Horizon Mismatch ({selected_ccy})**: **{float(pr['pct_budget_outside_tx_window']):.2f}%** of "
                    f"effective budgets fall outside `Transactions.csv`'s 2015–2026 extract (Pre-2015: **{fmt_money(float(pr['pre_2015_budget']), selected_ccy)}**, "
                    f"Post-2026: **{fmt_money(float(pr['post_2026_budget']), selected_ccy)}**)."
                )

        c_r1, c_r2 = st.columns(2)
        with c_r1:
            st.markdown("**1. Reporting-Period Horizon Mismatch (Budgets Outside 2015–2026)**")
            if not rc_period.empty:
                st.dataframe(rc_period, width='stretch', hide_index=True)
            st.markdown("**2. Budget Revisions (Original vs Revised, 2015–2026)**")
            if not rc_rev.empty:
                st.dataframe(rc_rev, width='stretch', hide_index=True)
            st.markdown(f"**3. Lifecycle Status Utilization ({selected_ccy})**")
            if not rc_status.empty:
                s_sub = rc_status[rc_status["currency"] == selected_ccy]
                if not s_sub.empty:
                    st.dataframe(s_sub, width='stretch', hide_index=True)
        with c_r2:
            st.markdown(f"**4. Schedule Delays vs Utilization ({selected_ccy})**")
            if not rc_delays.empty:
                d_sub = rc_delays[rc_delays["currency"] == selected_ccy]
                if not d_sub.empty:
                    fig_d = px.bar(
                        d_sub,
                        x="delay_bucket",
                        y="aggregate_utilization_pct",
                        color="comparable_activities",
                        title=f"Utilization % by Project Delay Bucket ({selected_ccy})",
                    )
                    st.plotly_chart(fig_d, width='stretch')
                    st.dataframe(d_sub, width='stretch', hide_index=True)

        st.markdown(f"**5. Unbudgeted Disbursement Donors ({selected_ccy})**")
        if not rc_unbud.empty:
            st.dataframe(rc_unbud[rc_unbud["currency"] == selected_ccy].head(20), width='stretch', hide_index=True)

        st.markdown(f"**6. Accounting Reversals (`transaction_value < 0`) by Donor ({selected_ccy})**")
        if not rc_rev_don.empty:
            st.dataframe(rc_rev_don[rc_rev_don["currency"] == selected_ccy].head(20), width='stretch', hide_index=True)

    # === 9. DATA QUALITY REPORT ===
    with tabs[8]:
        st.subheader("Data Quality, Cleaning & Source Reconciliation Audit")
        p4 = load_json_report("phase4_financial_validation.json")
        p5 = load_json_report("phase5_cleaning_report.json")
        p6 = load_json_report("phase6_reconciliation.json")

        if p5:
            q_rows = [
                {
                    "Dataset": "Activity.csv",
                    "Raw Rows": p5["activity"]["raw_rows"],
                    "Clean Rows": p5["activity"]["clean_rows"],
                    "Quarantined Rows": p5["activity"]["rejected_rows"],
                },
                {
                    "Dataset": "Budgets.csv",
                    "Raw Rows": p5["budgets"]["raw_rows"],
                    "Clean Rows": p5["budgets"]["clean_rows"],
                    "Quarantined Rows": p5["budgets"]["rejected_rows"],
                },
                {
                    "Dataset": "Transactions.csv",
                    "Raw Rows": p5["transactions"]["raw_rows"],
                    "Clean Rows": p5["transactions"]["clean_rows"],
                    "Quarantined Rows": p5["transactions"]["rejected_rows"],
                },
            ]
            st.markdown("**Pipeline Row Accounting**")
            st.dataframe(pd.DataFrame(q_rows), width='stretch', hide_index=True)

        col_q1, col_q2 = st.columns(2)
        with col_q1:
            if p5:
                st.markdown("**Budgets & Transactions Quarantine Reasons**")
                rej_b = pd.DataFrame(p5["budgets"].get("rejection_breakdown", []))
                rej_t = pd.DataFrame(p5["transactions"].get("rejection_breakdown", []))
                if not rej_b.empty:
                    rej_b["dataset"] = "Budgets"
                if not rej_t.empty:
                    rej_t["dataset"] = "Transactions"
                st.dataframe(pd.concat([rej_b, rej_t], ignore_index=True), width='stretch', hide_index=True)
        with col_q2:
            if p4:
                st.markdown("**Embedded Transaction Types in `Activity.csv` (Context)**")
                st.dataframe(pd.DataFrame(p4.get("activity_embedded_tx_type_counts", [])), width='stretch', hide_index=True)

        if p6:
            st.markdown(
                f"**Source Reconciliation Status**: `{'PASSED' if p6.get('reconciliation_passed') else 'FAILED'}` "
                f"(Max Budget Diff = `{p6.get('max_budget_reconciliation_diff', 0):.6e}`, "
                f"Max Tx Diff = `{p6.get('max_tx_reconciliation_diff', 0):.6e}`)"
            )
            st.dataframe(pd.DataFrame(p6.get("currency_reconciliation", [])), width='stretch', hide_index=True)


if __name__ == "__main__":
    main()
