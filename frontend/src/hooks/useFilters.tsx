import React, { createContext, useContext, useEffect, useState } from "react";
import { api, type GlobalFilterParams } from "../services/api";
import type { CurrencySummaryItem } from "../types/api";

interface FilterContextValue {
  filters: GlobalFilterParams;
  setCurrency: (c: string) => void;
  setYearRange: (start: number, end: number) => void;
  setCountry: (c: string) => void;
  setSector: (s: string) => void;
  setDonor: (d: string) => void;
  setSearch: (q: string) => void;
  resetFilters: () => void;
  currencies: CurrencySummaryItem[];
  darkMode: boolean;
  toggleDarkMode: () => void;
}

const DEFAULT_FILTERS: GlobalFilterParams = {
  currency: "USD",
  year_start: 2015,
  year_end: 2026,
  country: "",
  sector: "",
  donor: "",
  search: "",
};

const FilterContext = createContext<FilterContextValue | null>(null);

export const FilterProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [filters, setFilters] = useState<GlobalFilterParams>(DEFAULT_FILTERS);
  const [currencies, setCurrencies] = useState<CurrencySummaryItem[]>([]);
  const [darkMode, setDarkMode] = useState<boolean>(() => localStorage.getItem("aidintel_theme") === "dark");

  useEffect(() => {
    const root = document.documentElement;
    if (darkMode) {
      root.classList.add("dark");
      localStorage.setItem("aidintel_theme", "dark");
    } else {
      root.classList.remove("dark");
      localStorage.setItem("aidintel_theme", "light");
    }
  }, [darkMode]);

  useEffect(() => {
    api.getCurrencies().then(setCurrencies).catch(() => {});
  }, []);

  const value: FilterContextValue = {
    filters,
    currencies,
    darkMode,
    toggleDarkMode: () => setDarkMode((d) => !d),
    setCurrency: (currency) => setFilters((f) => ({ ...f, currency })),
    setYearRange: (year_start, year_end) => setFilters((f) => ({ ...f, year_start, year_end })),
    setCountry: (country) => setFilters((f) => ({ ...f, country })),
    setSector: (sector) => setFilters((f) => ({ ...f, sector })),
    setDonor: (donor) => setFilters((f) => ({ ...f, donor })),
    setSearch: (search) => setFilters((f) => ({ ...f, search })),
    resetFilters: () => setFilters(DEFAULT_FILTERS),
  };

  return <FilterContext.Provider value={value}>{children}</FilterContext.Provider>;
};

export function useFilters(): FilterContextValue {
  const ctx = useContext(FilterContext);
  if (!ctx) throw new Error("useFilters must be used within FilterProvider");
  return ctx;
}
