import React, { useState } from "react";
import { FilterProvider } from "./hooks/useFilters";
import { AppLayout, type PageId } from "./layouts/AppLayout";
import { ExecutiveOverviewPage } from "./pages/ExecutiveOverviewPage";
import { GlobalMapPage } from "./pages/GlobalMapPage";
import { CountryIntelligencePage } from "./pages/CountryIntelligencePage";
import { SectorIntelligencePage } from "./pages/SectorIntelligencePage";
import { DonorIntelligencePage } from "./pages/DonorIntelligencePage";
import { BudgetVsDisbursementPage } from "./pages/BudgetVsDisbursementPage";
import { FundingGapPage } from "./pages/FundingGapPage";
import { RootCauseExplorerPage } from "./pages/RootCauseExplorerPage";
import { PredictiveIntelligencePage } from "./pages/PredictiveIntelligencePage";
import { DataQualityPage } from "./pages/DataQualityPage";
import { ActivityExplorerPage } from "./pages/ActivityExplorerPage";
import { ReportsDownloadsPage } from "./pages/ReportsDownloadsPage";

function renderPage(page: PageId) {
  switch (page) {
    case "overview":
      return <ExecutiveOverviewPage />;
    case "map":
      return <GlobalMapPage />;
    case "countries":
      return <CountryIntelligencePage />;
    case "sectors":
      return <SectorIntelligencePage />;
    case "donors":
      return <DonorIntelligencePage />;
    case "budget-vs-disbursement":
      return <BudgetVsDisbursementPage />;
    case "funding-gaps":
      return <FundingGapPage />;
    case "root-causes":
      return <RootCauseExplorerPage />;
    case "predictive":
      return <PredictiveIntelligencePage />;
    case "data-quality":
      return <DataQualityPage />;
    case "activities":
      return <ActivityExplorerPage />;
    case "reports":
      return <ReportsDownloadsPage />;
  }
}

export const App: React.FC = () => {
  const [page, setPage] = useState<PageId>("overview");

  return (
    <FilterProvider>
      <AppLayout activePage={page} onNavigate={setPage}>
        {renderPage(page)}
      </AppLayout>
    </FilterProvider>
  );
};

export default App;
