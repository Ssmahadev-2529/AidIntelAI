import React from "react";
import type { DevProvenance } from "../types/api";

interface ProvenanceBannerProps {
  provenance: DevProvenance;
}

export const ProvenanceBanner: React.FC<ProvenanceBannerProps> = ({ provenance }) => (
  <section className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-4 text-[12px] text-[var(--p-muted)] space-y-1.5">
    <div className="flex flex-wrap items-center justify-between gap-2 text-[var(--p-ink)] font-medium">
      <span>Data Provenance, Coverage &amp; Scope Guardrails</span>
      <span className="font-mono text-[11px] text-[var(--p-muted)]">
        WDI: {provenance.wdi_observation_window} · IATI: {provenance.aligned_financial_window} · Coverage:{" "}
        {provenance.country_coverage.need_index_scored_countries}/
        {provenance.country_coverage.iati_recipient_countries_total} scored
      </span>
    </div>
    <p>
      <strong className="text-[var(--p-ink)]">Missing-Data Policy:</strong> {provenance.missing_data_policy} Unmapped
      territories: {provenance.country_coverage.unmatched_non_wdi_territories.join(", ") || "None"}.
    </p>
    <p>
      <strong className="text-[var(--p-ink)]">Financial Distinction:</strong> {provenance.financial_definition_note}
    </p>
    <p>
      <strong className="text-[var(--p-ink)]">Portfolio Scope:</strong> {provenance.scope_limitation}{" "}
      {provenance.aiddata_status}
    </p>
  </section>
);
