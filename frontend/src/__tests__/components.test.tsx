import { describe, expect, it, vi } from "vitest";
import "@testing-library/jest-dom/vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import React from "react";
import { KpiCard } from "../components/KpiCard";
import { EmptyState, ErrorState, LoadingState } from "../components/StateViews";
import { DataTable } from "../components/DataTable";
import { ProvenanceBanner } from "../components/ProvenanceBanner";
import { WorldAidMap } from "../components/WorldAidMap";
import { formatCompactMoney, formatMoney, formatPct } from "../utils/format";
import { COUNTRY_GEO } from "../utils/countryGeo";

vi.mock("react-leaflet", () => ({
  MapContainer: ({ children }: { children?: React.ReactNode }) => (
    <div data-testid="leaflet-map">{children}</div>
  ),
  TileLayer: ({ url }: { url: string }) => <div data-testid="leaflet-tiles" data-url={url} />,
  CircleMarker: ({
    eventHandlers,
    children,
  }: {
    eventHandlers?: { click?: () => void };
    children?: React.ReactNode;
  }) => (
    <div data-testid="leaflet-marker" onClick={() => eventHandlers?.click?.()}>
      {children}
    </div>
  ),
  Tooltip: ({ children }: { children?: React.ReactNode }) => <div data-testid="leaflet-tooltip">{children}</div>,
}));

describe("Utility & Geo Helpers", () => {
  it("formats currency values cleanly without losing units", () => {
    expect(formatCompactMoney(30_415_586_111.78, "USD")).toBe("USD 30.42B");
    expect(formatCompactMoney(283_670_000, "USD")).toBe("USD 283.67M");
    expect(formatCompactMoney(null, "EUR")).toBe("N/A");
    expect(formatMoney(1250.5, "INR")).toContain("INR");
    expect(formatPct(119.9)).toBe("119.90%");
    expect(formatPct(undefined)).toBe("N/A");
  });

  it("supports all 185 recipient ISO-2 coordinates without API credentials", () => {
    const india = COUNTRY_GEO["IN"];
    expect(india).toBeDefined();
    expect(india.name).toBe("India");
    expect(Object.keys(COUNTRY_GEO).length).toBe(185);
  });
});

describe("Core Dashboard UI & Zero-Key Leaflet Map Components", () => {
  it("renders KpiCard label, value, and subtitle", () => {
    render(<KpiCard label="Comparable Budget" value="USD 30.42B" subtitle="1,763 activities" accent="blue" />);
    expect(screen.getByText("Comparable Budget")).toBeInTheDocument();
    expect(screen.getByText("USD 30.42B")).toBeInTheDocument();
    expect(screen.getByText("1,763 activities")).toBeInTheDocument();
  });

  it("renders Loading, Error, and Empty state components", () => {
    render(
      <>
        <LoadingState label="Fetching Parquet..." />
        <ErrorState message="Backend offline" />
        <EmptyState message="Zero activities" />
      </>
    );
    expect(screen.getByText("Fetching Parquet...")).toBeInTheDocument();
    expect(screen.getByText("Backend offline")).toBeInTheDocument();
    expect(screen.getByText("Zero activities")).toBeInTheDocument();
  });

  it("renders DataTable rows, triggers row click and pagination", () => {
    const onRowClick = vi.fn();
    const onPageChange = vi.fn();
    const rows = [
      { id: "ACT-1", amount: 500 },
      { id: "ACT-2", amount: 1200 },
    ];
    render(
      <DataTable
        columns={[
          { key: "id", header: "ID", render: (r) => r.id },
          { key: "amt", header: "Amount", align: "right", render: (r) => `$${r.amount}` },
        ]}
        rows={rows}
        rowKey={(r) => r.id}
        onRowClick={onRowClick}
        page={1}
        totalPages={3}
        totalItems={6}
        onPageChange={onPageChange}
      />
    );

    fireEvent.click(screen.getByText("ACT-1"));
    expect(onRowClick).toHaveBeenCalledWith(rows[0]);

    fireEvent.click(screen.getByRole("button", { name: /Next/i }));
    expect(onPageChange).toHaveBeenCalledWith(2);
  });

  it("renders Leaflet markers without API keys, filters missing coordinates, and supports CARTO & OSM tiles", () => {
    const onSelect = vi.fn();
    const countries = [
      {
        country_code: "IN",
        currency: "USD",
        activity_count: 5245,
        weighted_budget: 29800000000,
        weighted_net_disbursement: 74900000000,
        weighted_gross_disbursement: 75000000000,
        unweighted_budget_exposure: 30415586111,
        unweighted_disbursement_exposure: 75493152647,
      },
      {
        country_code: "ZZ_MISSING",
        currency: "USD",
        activity_count: 10,
        weighted_budget: 1000,
        weighted_net_disbursement: 500,
        weighted_gross_disbursement: 500,
        unweighted_budget_exposure: 1000,
        unweighted_disbursement_exposure: 500,
      },
    ];

    const { rerender } = render(
      <WorldAidMap
        countries={countries}
        metric="weighted_net_disbursement"
        selectedCountry={null}
        onSelectCountry={onSelect}
        darkMode={false}
        tileProvider="carto"
      />
    );

    expect(screen.getByTestId("leaflet-tiles").getAttribute("data-url")).toContain("cartocdn.com");
    const markers = screen.getAllByTestId("leaflet-marker");
    expect(markers).toHaveLength(1);
    expect(screen.getByTestId("leaflet-tooltip")).toHaveTextContent("India (IN)");

    fireEvent.click(markers[0]);
    expect(onSelect).toHaveBeenCalledWith("IN");

    rerender(
      <WorldAidMap
        countries={countries}
        metric="weighted_budget"
        selectedCountry="IN"
        onSelectCountry={onSelect}
        darkMode={false}
        tileProvider="osm"
      />
    );
    expect(screen.getByTestId("leaflet-tiles").getAttribute("data-url")).toContain("openstreetmap.org");
  });

  it("renders ProvenanceBanner coverage, missing-data policy, and portfolio scope boundaries", () => {
    render(
      <ProvenanceBanner
        provenance={{
          data_sources: ["IATI", "WDI"],
          aligned_financial_window: "2015-2026",
          wdi_observation_window: "2010:2025",
          wdi_retrieved_utc: "2026-12-13T11:52:23Z",
          pyspark_processed_utc: "2026-12-13T11:55:33Z",
          country_coverage: {
            iati_recipient_countries_total: 185,
            wdi_matched_countries: 179,
            need_index_scored_countries: 179,
            unmatched_non_wdi_territories: ["MS", "TW"],
          },
          missing_data_policy: "Missing observations remain null.",
          financial_definition_note: "Transactions.csv contains Disbursements only.",
          scope_selected: "multi_country_co_recipient",
          scope_limitation: "India anchored dataset.",
          aiddata_status: "Not integrated.",
        }}
      />
    );
    expect(screen.getByText(/179\/185 scored/i)).toBeInTheDocument();
    expect(screen.getByText(/Missing observations remain null\./i)).toBeInTheDocument();
  });
});
