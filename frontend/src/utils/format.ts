export function formatCompactMoney(val: number | null | undefined, currency: string): string {
  if (val === null || val === undefined || Number.isNaN(val)) return "N/A";
  const abs = Math.abs(val);
  if (abs >= 1e9) return `${currency} ${(val / 1e9).toFixed(2)}B`;
  if (abs >= 1e6) return `${currency} ${(val / 1e6).toFixed(2)}M`;
  if (abs >= 1e3) return `${currency} ${(val / 1e3).toFixed(1)}K`;
  return `${currency} ${val.toLocaleString(undefined, { maximumFractionDigits: 2 })}`;
}

export function formatMoney(val: number | null | undefined, currency?: string): string {
  if (val === null || val === undefined || Number.isNaN(val)) return "N/A";
  const formatted = val.toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  return currency ? `${currency} ${formatted}` : formatted;
}

export function formatPct(val: number | null | undefined): string {
  if (val === null || val === undefined || Number.isNaN(val)) return "N/A";
  return `${val.toFixed(2)}%`;
}
