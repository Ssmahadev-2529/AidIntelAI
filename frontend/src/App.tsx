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
import { DevNeedOverviewPage } from "./pages/DevNeedOverviewPage";
import { DevCountryAnalysisPage } from "./pages/DevCountryAnalysisPage";
import { DevSectorMismatchPage } from "./pages/DevSectorMismatchPage";
import { DevMismatchMapPage } from "./pages/DevMismatchMapPage";
import { DevStatisticalAnalysisPage } from "./pages/DevStatisticalAnalysisPage";
import { DevRecommendationsPage } from "./pages/DevRecommendationsPage";
import { AiResearchAssistantPage } from "./pages/AiResearchAssistantPage";
import { ProposalIntelligencePage } from "./pages/ProposalIntelligencePage";
import { DevImpactMonitoringPage } from "./pages/DevImpactMonitoringPage";
import { PovertyVsAidPage } from "./pages/PovertyVsAidPage";
import { HealthcareVsAidPage } from "./pages/HealthcareVsAidPage";
import { SparkPerformanceLabPage } from "./pages/SparkPerformanceLabPage";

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
    case "need-overview":
      return <DevNeedOverviewPage />;
    case "need-country":
      return <DevCountryAnalysisPage />;
    case "need-sector":
      return <DevSectorMismatchPage />;
    case "need-map":
      return <DevMismatchMapPage />;
    case "need-stats":
      return <DevStatisticalAnalysisPage />;
    case "need-recommendations":
      return <DevRecommendationsPage />;
    case "ai-assistant":
      return <AiResearchAssistantPage />;
    case "proposals":
      return <ProposalIntelligencePage />;
    case "impact":
      return <DevImpactMonitoringPage />;
    case "poverty-aid":
      return <PovertyVsAidPage />;
    case "health-aid":
      return <HealthcareVsAidPage />;
    case "spark-lab":
      return <SparkPerformanceLabPage />;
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
