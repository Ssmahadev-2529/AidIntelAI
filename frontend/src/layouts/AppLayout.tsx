import React, { useEffect, useRef, useState } from "react";
import {
  Activity,
  BarChart3,
  Brain,
  Briefcase,
  Building2,
  Compass,
  Cpu,
  Download,
  FileCheck2,
  GitCompare,
  Globe2,
  HeartPulse,
  Layers,
  LayoutDashboard,
  Lightbulb,
  LineChart,
  MapPin,
  Menu,
  Moon,
  RotateCcw,
  Scale,
  Search,
  ShieldAlert,
  Sigma,
  Sparkles,
  Sun,
  TrendingUp,
  UserCheck,
  Users,
  X,
} from "lucide-react";
import { useFilters } from "../hooks/useFilters";
import { API_BASE, api } from "../services/api";
import type { GlobalSearchResponse } from "../types/api";

export type PageId =
  | "overview"
  | "map"
  | "countries"
  | "sectors"
  | "donors"
  | "budget-vs-disbursement"
  | "funding-gaps"
  | "root-causes"
  | "predictive"
  | "data-quality"
  | "activities"
  | "reports"
  | "need-overview"
  | "poverty-aid"
  | "health-aid"
  | "need-country"
  | "need-sector"
  | "need-map"
  | "need-stats"
  | "need-recommendations"
  | "ai-assistant"
  | "proposals"
  | "impact"
  | "spark-lab";

interface NavItem {
  id: PageId;
  label: string;
  section: "AID FLOW INTELLIGENCE" | "DEVELOPMENT NEED INTELLIGENCE" | "PRACTITIONER WORKFLOWS & AI";
  icon: React.FC<{ className?: string }>;
}

const NAV_ITEMS: NavItem[] = [
  { id: "overview", label: "Executive Overview", section: "AID FLOW INTELLIGENCE", icon: LayoutDashboard },
  { id: "map", label: "Global Funding Map", section: "AID FLOW INTELLIGENCE", icon: Globe2 },
  { id: "countries", label: "Country Intelligence", section: "AID FLOW INTELLIGENCE", icon: BarChart3 },
  { id: "sectors", label: "Sector Intelligence", section: "AID FLOW INTELLIGENCE", icon: Layers },
  { id: "donors", label: "Donor Intelligence", section: "AID FLOW INTELLIGENCE", icon: Building2 },
  { id: "budget-vs-disbursement", label: "Budget vs Disbursement", section: "AID FLOW INTELLIGENCE", icon: Scale },
  { id: "funding-gaps", label: "Funding Gap Investigation", section: "AID FLOW INTELLIGENCE", icon: TrendingUp },
  { id: "root-causes", label: "Root-Cause Explorer", section: "AID FLOW INTELLIGENCE", icon: ShieldAlert },
  { id: "predictive", label: "Predictive Intelligence", section: "AID FLOW INTELLIGENCE", icon: Brain },
  { id: "data-quality", label: "Data Quality & Transparency", section: "AID FLOW INTELLIGENCE", icon: FileCheck2 },
  { id: "activities", label: "Activity Explorer", section: "AID FLOW INTELLIGENCE", icon: Search },
  { id: "reports", label: "Reports & Downloads", section: "AID FLOW INTELLIGENCE", icon: Download },
  { id: "need-overview", label: "Development Need Overview", section: "DEVELOPMENT NEED INTELLIGENCE", icon: Compass },
  { id: "poverty-aid", label: "Poverty & Aid Analysis", section: "DEVELOPMENT NEED INTELLIGENCE", icon: Users },
  { id: "health-aid", label: "Healthcare & Aid Analysis", section: "DEVELOPMENT NEED INTELLIGENCE", icon: HeartPulse },
  { id: "need-country", label: "Country Need vs Aid", section: "DEVELOPMENT NEED INTELLIGENCE", icon: GitCompare },
  { id: "need-sector", label: "Sector Mismatch Analysis", section: "DEVELOPMENT NEED INTELLIGENCE", icon: Activity },
  { id: "need-map", label: "Global Mismatch Map", section: "DEVELOPMENT NEED INTELLIGENCE", icon: MapPin },
  { id: "need-stats", label: "Statistical Analysis", section: "DEVELOPMENT NEED INTELLIGENCE", icon: Sigma },
  { id: "need-recommendations", label: "Evidence Recommendations", section: "DEVELOPMENT NEED INTELLIGENCE", icon: Lightbulb },
  { id: "ai-assistant", label: "AI Research Assistant", section: "PRACTITIONER WORKFLOWS & AI", icon: Sparkles },
  { id: "proposals", label: "Proposal Intelligence", section: "PRACTITIONER WORKFLOWS & AI", icon: Briefcase },
  { id: "impact", label: "Impact Monitoring", section: "PRACTITIONER WORKFLOWS & AI", icon: LineChart },
  { id: "spark-lab", label: "Spark Performance Lab", section: "PRACTITIONER WORKFLOWS & AI", icon: Cpu },
];

interface AppLayoutProps {
  activePage: PageId;
  onNavigate: (page: PageId) => void;
  children: React.ReactNode;
}

export const AppLayout: React.FC<AppLayoutProps> = ({ activePage, onNavigate, children }) => {
  const {
    filters,
    currencies,
    darkMode,
    toggleDarkMode,
    setCurrency,
    setYearRange,
    setCountry,
    setSector,
    setDonor,
    setSearch,
    resetFilters,
  } = useFilters();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [authModalOpen, setAuthModalOpen] = useState(false);
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [authUser, setAuthUser] = useState<{ username: string; role: string } | null>(() => {
    const raw = localStorage.getItem("aidintel_user");
    try {
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  });
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [authErr, setAuthErr] = useState<string | null>(null);
  const [quickSearch, setQuickSearch] = useState("");
  const [quickResults, setQuickResults] = useState<GlobalSearchResponse | null>(null);
  const [quickOpen, setQuickOpen] = useState(false);
  const quickSearchRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const onMouseDown = (ev: MouseEvent) => {
      if (quickSearchRef.current && !quickSearchRef.current.contains(ev.target as Node)) {
        setQuickOpen(false);
      }
    };
    const onKeyDown = (ev: KeyboardEvent) => {
      if (ev.key === "Escape") setQuickOpen(false);
    };
    document.addEventListener("mousedown", onMouseDown);
    document.addEventListener("keydown", onKeyDown);
    return () => {
      document.removeEventListener("mousedown", onMouseDown);
      document.removeEventListener("keydown", onKeyDown);
    };
  }, []);

  useEffect(() => {
    const q = quickSearch.trim();
    if (q.length < 2) {
      setQuickResults(null);
      return;
    }
    let cancelled = false;
    const t = setTimeout(() => {
      api
        .globalSearch(q, 5)
        .then((res) => {
          if (!cancelled) {
            setQuickResults(res);
            setQuickOpen(true);
          }
        })
        .catch(() => {
          if (!cancelled) setQuickResults(null);
        });
    }, 220);
    return () => {
      cancelled = true;
      clearTimeout(t);
    };
  }, [quickSearch]);

  const handleAuthSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthErr(null);
    const endpoint = authMode === "login" ? `${API_BASE}/auth/login` : `${API_BASE}/auth/register`;
    const body = authMode === "login" ? { username, password } : { username, email, password };
    try {
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
      localStorage.setItem("aidintel_token", data.access_token);
      localStorage.setItem("aidintel_user", JSON.stringify(data.user));
      setAuthUser(data.user);
      setAuthModalOpen(false);
      setPassword("");
    } catch (err: any) {
      setAuthErr(err.message || "Authentication failed");
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("aidintel_token");
    localStorage.removeItem("aidintel_user");
    setAuthUser(null);
  };

  const currencyList =
    currencies.length > 0
      ? currencies.map((c) => c.currency)
      : ["USD", "EUR", "GBP", "CAD", "INR", "JPY", "AUD", "CHF", "SEK", "NOK", "DKK", "NZD", "ZAR", "KRW", "CNY", "AED"];

  const currentNav = NAV_ITEMS.find((n) => n.id === activePage);

  return (
    <div className="min-h-screen flex bg-[var(--p-bg)] text-[var(--p-ink)]">
      <a className="skip-link" href="#main-content">
        Skip to content
      </a>

      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-black/50 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Architectural Dark Charcoal Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 shrink-0 bg-[#1c1c1c] text-[#f1f1ef] flex flex-col border-r border-white/10 transform transition-all duration-200 ${
          sidebarOpen ? "translate-x-0 w-64" : "-translate-x-full w-64"
        } ${sidebarCollapsed ? "lg:hidden" : "lg:static lg:translate-x-0 lg:w-64"}`}
      >
        <div className="px-5 h-[68px] border-b border-white/10 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true" className="shrink-0">
              <rect width="24" height="24" rx="4" fill="#262626" stroke="rgba(241,241,239,0.16)" />
              <circle cx="12" cy="12" r="5.5" fill="none" stroke="#8fa68e" strokeWidth="2.2" />
              <circle cx="12" cy="12" r="1.8" fill="#f1f1ef" />
            </svg>
            <div>
              <div className="text-[15px] font-medium tracking-[-0.02em] text-[#f1f1ef]">AIDINTEL</div>
              <div className="text-[13px] leading-none text-[#9a9b96] mt-0.5">BDA-495 Accountability</div>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden min-h-[36px] min-w-[36px] flex items-center justify-center rounded-[4px] hover:bg-white/10 text-[#9a9b96]"
            aria-label="Close navigation"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto py-3 px-2.5 space-y-3" aria-label="Primary workspace navigation">
          {(["AID FLOW INTELLIGENCE", "DEVELOPMENT NEED INTELLIGENCE", "PRACTITIONER WORKFLOWS & AI"] as const).map((sec) => (
            <div key={sec} className="space-y-0.5">
              <div className="px-3 pt-1 pb-1 text-[10px] font-semibold tracking-wider text-[#9a9b96] uppercase">
                {sec}
              </div>
              {NAV_ITEMS.filter((i) => i.section === sec).map((item) => {
                const Icon = item.icon;
                const active = activePage === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    aria-current={active ? "page" : undefined}
                    onClick={() => {
                      onNavigate(item.id);
                      setSidebarOpen(false);
                    }}
                    className={`ts-btn relative w-full flex items-center gap-2.5 px-3 min-h-[38px] rounded-[4px] text-[13px] font-medium transition-colors ${
                      active
                        ? "bg-[#262626] text-[#f1f1ef]"
                        : "text-[#9a9b96] hover:bg-white/5 hover:text-[#f1f1ef]"
                    }`}
                  >
                    {active && (
                      <span
                        className="absolute left-0 top-1.5 bottom-1.5 w-[2px] bg-[#8fa68e] rounded-r"
                        aria-hidden="true"
                      />
                    )}
                    <Icon className={`w-4 h-4 shrink-0 ${active ? "text-[#8fa68e]" : ""}`} />
                    <span className="truncate">{item.label}</span>
                  </button>
                );
              })}
            </div>
          ))}
        </nav>

        <div className="px-4 py-3.5 border-t border-white/10 text-[13px] text-[#9a9b96] space-y-1">
          <div className="flex items-center gap-2 text-[#f1f1ef]">
            <span className="w-1.5 h-1.5 rounded-full bg-[#8fa68e]" aria-hidden="true" />
            <span>IATI Parquet Ledger</span>
          </div>
          <div className="font-mono text-[13px]">Window: 2015–2026</div>
        </div>
      </aside>

      {/* Main Column */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Flat Opaque Top Header with Hairline */}
        <header className="bg-[var(--p-surface)] border-b border-[var(--p-hairline)] px-4 sm:px-6 py-3">
          <div className="max-w-[1600px] mx-auto space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <button
                  type="button"
                  onClick={() => {
                    if (window.innerWidth >= 1024) {
                      setSidebarCollapsed((c) => !c);
                    } else {
                      setSidebarOpen(true);
                    }
                  }}
                  className="ts-btn min-h-[40px] min-w-[40px] flex items-center justify-center rounded-[4px] border border-[var(--p-hairline-strong)]"
                  aria-label="Open navigation"
                  title="Toggle sidebar navigation"
                >
                  <Menu className="w-4 h-4" />
                </button>
                <div>
                  <h1 className="text-lg sm:text-[22px] font-medium tracking-[-0.03em] leading-tight text-[var(--p-ink)]">
                    {currentNav?.label || "AIDINTEL"}
                  </h1>
                  <p className="text-[13px] text-[var(--p-muted)] mt-0.5">
                    Native currency isolation active ·{" "}
                    <span className="font-mono font-medium text-[var(--p-accent)]">{filters.currency}</span> (
                    <span className="font-mono">{filters.year_start}–{filters.year_end}</span>)
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-2">
                <div ref={quickSearchRef} className="relative hidden md:block">
                  <div className="relative flex items-center">
                    <Search className="w-3.5 h-3.5 text-[var(--p-muted)] absolute left-2.5 pointer-events-none" />
                    <input
                      type="text"
                      value={quickSearch}
                      onChange={(e) => setQuickSearch(e.target.value)}
                      onFocus={() => quickResults && setQuickOpen(true)}
                      placeholder="Global jump (country, donor, sector, ID)…"
                      aria-label="Unified global search"
                      className="w-64 lg:w-72 min-h-[40px] pl-8 pr-7 text-[13px] rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
                    />
                    {quickSearch && (
                      <button
                        type="button"
                        aria-label="Clear global search"
                        onClick={() => {
                          setQuickSearch("");
                          setQuickResults(null);
                          setQuickOpen(false);
                        }}
                        className="absolute right-2 text-[var(--p-muted)] hover:text-[var(--p-ink)]"
                      >
                        <X className="w-3.5 h-3.5" />
                      </button>
                    )}
                  </div>

                  {quickOpen && quickResults && (
                    <div
                      role="listbox"
                      aria-label="Global search results"
                      className="absolute right-0 mt-1.5 w-80 max-h-96 overflow-y-auto z-50 rounded-[8px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] shadow-xl p-2 space-y-2 text-[13px]"
                    >
                      {quickResults.countries.length === 0 &&
                      quickResults.donors.length === 0 &&
                      quickResults.sectors.length === 0 &&
                      quickResults.activities.length === 0 ? (
                        <div className="px-2 py-2 text-[var(--p-muted)]">No matching records in DataStore.</div>
                      ) : (
                        <>
                          {quickResults.countries.length > 0 && (
                            <div>
                              <div className="px-2 py-1 text-[11px] font-semibold uppercase tracking-wider text-[var(--p-muted)]">
                                Countries
                              </div>
                              {quickResults.countries.map((c) => (
                                <button
                                  key={c.code}
                                  type="button"
                                  onClick={() => {
                                    setCountry(c.code);
                                    onNavigate("need-country");
                                    setQuickOpen(false);
                                  }}
                                  className="w-full text-left px-2 py-1.5 rounded hover:bg-[var(--p-surface-2)] flex justify-between"
                                >
                                  <span>{c.label}</span>
                                  <span className="font-mono text-[12px] text-[var(--p-accent)]">{c.code}</span>
                                </button>
                              ))}
                            </div>
                          )}
                          {quickResults.donors.length > 0 && (
                            <div>
                              <div className="px-2 py-1 text-[11px] font-semibold uppercase tracking-wider text-[var(--p-muted)]">
                                Donors
                              </div>
                              {quickResults.donors.map((d) => (
                                <button
                                  key={d.ref}
                                  type="button"
                                  onClick={() => {
                                    setDonor(d.label);
                                    onNavigate("donors");
                                    setQuickOpen(false);
                                  }}
                                  className="w-full text-left px-2 py-1.5 rounded hover:bg-[var(--p-surface-2)] truncate"
                                >
                                  {d.label}
                                </button>
                              ))}
                            </div>
                          )}
                          {quickResults.sectors.length > 0 && (
                            <div>
                              <div className="px-2 py-1 text-[11px] font-semibold uppercase tracking-wider text-[var(--p-muted)]">
                                Sectors
                              </div>
                              {quickResults.sectors.map((s) => (
                                <button
                                  key={s.code}
                                  type="button"
                                  onClick={() => {
                                    setSector(s.label);
                                    onNavigate("sectors");
                                    setQuickOpen(false);
                                  }}
                                  className="w-full text-left px-2 py-1.5 rounded hover:bg-[var(--p-surface-2)] truncate"
                                >
                                  {s.label} ({s.code})
                                </button>
                              ))}
                            </div>
                          )}
                          {quickResults.activities.length > 0 && (
                            <div>
                              <div className="px-2 py-1 text-[11px] font-semibold uppercase tracking-wider text-[var(--p-muted)]">
                                Activities
                              </div>
                              {quickResults.activities.map((a) => (
                                <button
                                  key={a.id}
                                  type="button"
                                  onClick={() => {
                                    setSearch(a.id);
                                    onNavigate("activities");
                                    setQuickOpen(false);
                                  }}
                                  className="w-full text-left px-2 py-1.5 rounded hover:bg-[var(--p-surface-2)] truncate"
                                >
                                  <span className="font-mono text-[12px] text-[var(--p-accent)] mr-1.5">{a.id}</span>
                                  {a.label}
                                </button>
                              ))}
                            </div>
                          )}
                        </>
                      )}
                    </div>
                  )}
                </div>

                <button
                  type="button"
                  onClick={() => (authUser ? handleLogout() : setAuthModalOpen(true))}
                  className="ts-btn inline-flex items-center gap-1.5 min-h-[40px] px-3.5 text-[13px] font-medium rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)] hover:bg-[var(--p-surface-2)]"
                >
                  <UserCheck className="w-4 h-4 text-[var(--p-accent)]" />
                  {authUser ? `${authUser.username} (${authUser.role}) · Sign out` : "Sign In"}
                </button>

                <button
                  type="button"
                  onClick={toggleDarkMode}
                  title="Toggle dark/light theme"
                  aria-label="Toggle dark mode"
                  className="ts-btn min-h-[40px] min-w-[40px] flex items-center justify-center rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] hover:bg-[var(--p-surface-2)]"
                >
                  {darkMode ? (
                    <Sun className="w-4 h-4 text-[#d69e2e]" />
                  ) : (
                    <Moon className="w-4 h-4 text-[var(--p-muted)]" />
                  )}
                </button>
              </div>
            </div>

            {/* Horizontal Top Navigation Bar */}
            <nav
              aria-label="Top navigation bar"
              className="flex items-center gap-1 overflow-x-auto pt-2 border-t border-[var(--p-hairline)]"
            >
              {NAV_ITEMS.map((item) => {
                const active = activePage === item.id;
                return (
                  <a
                    key={item.id}
                    href={`#${item.id}`}
                    aria-current={active ? "page" : undefined}
                    onClick={(e) => {
                      e.preventDefault();
                      onNavigate(item.id);
                    }}
                    className={`relative shrink-0 px-3 py-2 text-[13px] font-medium whitespace-nowrap rounded-[4px] transition-colors ${
                      active
                        ? "text-[var(--p-ink)] bg-[var(--p-surface-2)]"
                        : "text-[var(--p-muted)] hover:text-[var(--p-ink)] hover:bg-[var(--p-surface-2)]/60"
                    }`}
                  >
                    {item.label}
                    {active && (
                      <span
                        className="absolute left-2 right-2 bottom-0 h-[2px] bg-[var(--p-accent)]"
                        aria-hidden="true"
                      />
                    )}
                  </a>
                );
              })}
            </nav>

            {/* Crisp Sharp Filter Strip */}
            <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-[var(--p-hairline)]">
              <select
                aria-label="Currency filter"
                value={filters.currency}
                onChange={(e) => setCurrency(e.target.value)}
                className="min-h-[38px] px-2.5 text-[13px] font-mono font-medium rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
              >
                {currencyList.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>

              <div className="flex items-center gap-1.5 text-[13px] text-[var(--p-muted)]">
                <span>Years:</span>
                <input
                  type="number"
                  aria-label="Year start"
                  min={1990}
                  max={2054}
                  value={filters.year_start}
                  onChange={(e) => setYearRange(Number(e.target.value) || 2015, filters.year_end)}
                  className="w-[72px] min-h-[38px] px-2 font-mono text-[13px] rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
                />
                <span>–</span>
                <input
                  type="number"
                  aria-label="Year end"
                  min={1990}
                  max={2054}
                  value={filters.year_end}
                  onChange={(e) => setYearRange(filters.year_start, Number(e.target.value) || 2026)}
                  className="w-[72px] min-h-[38px] px-2 font-mono text-[13px] rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
                />
              </div>

              <input
                type="text"
                placeholder="Country (e.g. IN)"
                aria-label="Country code filter"
                value={filters.country || ""}
                onChange={(e) => setCountry(e.target.value.toUpperCase())}
                className="w-32 min-h-[38px] px-2.5 text-[13px] rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
              />

              <input
                type="text"
                placeholder="Sector / keyword"
                aria-label="Sector filter"
                value={filters.sector || ""}
                onChange={(e) => setSector(e.target.value)}
                className="w-36 min-h-[38px] px-2.5 text-[13px] rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
              />

              <input
                type="text"
                placeholder="Donor / org"
                aria-label="Donor filter"
                value={filters.donor || ""}
                onChange={(e) => setDonor(e.target.value)}
                className="w-36 min-h-[38px] px-2.5 text-[13px] rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
              />

              <input
                type="text"
                placeholder="Search ID / title"
                aria-label="Search filter"
                value={filters.search || ""}
                onChange={(e) => setSearch(e.target.value)}
                className="flex-1 min-w-[160px] max-w-xs min-h-[38px] px-2.5 text-[13px] rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
              />

              <button
                type="button"
                onClick={resetFilters}
                title="Reset filters"
                className="ts-btn inline-flex items-center gap-1.5 min-h-[38px] px-3 text-[13px] font-medium rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)] hover:bg-[var(--p-surface-2)]"
              >
                <RotateCcw className="w-3.5 h-3.5" /> Reset
              </button>
            </div>
          </div>
        </header>

        <main id="main-content" className="flex-1 p-4 sm:p-6 max-w-[1600px] w-full mx-auto ts-enter">
          {children}
        </main>
      </div>

      {authModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/60 flex items-center justify-center p-4">
          <div className="bg-[var(--p-surface)] border border-[var(--p-hairline-strong)] rounded-[8px] max-w-sm w-full p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-medium tracking-[-0.02em]">
                {authMode === "login" ? "Sign in to AIDINTEL" : "Create viewer account"}
              </h2>
              <button
                type="button"
                onClick={() => setAuthModalOpen(false)}
                aria-label="Close auth modal"
                className="min-h-[36px] min-w-[36px] flex items-center justify-center rounded-[4px] hover:bg-[var(--p-surface-2)]"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <form onSubmit={handleAuthSubmit} className="space-y-3 text-[13px]">
              <input
                type="text"
                required
                placeholder="Username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="w-full min-h-[42px] px-3 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
              />
              {authMode === "register" && (
                <input
                  type="email"
                  required
                  placeholder="Email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full min-h-[42px] px-3 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
                />
              )}
              <input
                type="password"
                required
                placeholder="Password (min 8 chars)"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full min-h-[42px] px-3 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)]"
              />
              {authErr && <div className="text-[#9b2c2c] dark:text-[#e57373]">{authErr}</div>}
              <button
                type="submit"
                className="ts-btn w-full min-h-[44px] rounded-[4px] bg-[var(--p-accent)] text-[var(--p-accent-ink)] font-medium"
              >
                {authMode === "login" ? "Sign In" : "Register"}
              </button>
            </form>
            <button
              type="button"
              onClick={() => {
                setAuthMode(authMode === "login" ? "register" : "login");
                setAuthErr(null);
              }}
              className="text-[13px] font-medium text-[var(--p-accent)] hover:underline"
            >
              {authMode === "login" ? "Need an account? Register as viewer" : "Already have an account? Sign in"}
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
