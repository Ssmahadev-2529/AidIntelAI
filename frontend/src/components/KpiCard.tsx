import React from "react";

interface KpiCardProps {
  label: string;
  value: string;
  subtitle?: string;
  accent?: "blue" | "emerald" | "amber" | "rose" | "slate";
}

const DOT_MAP: Record<NonNullable<KpiCardProps["accent"]>, string> = {
  blue: "bg-[#2f5e4e] dark:bg-[#8fa68e]",
  emerald: "bg-[#2f5e4e] dark:bg-[#8fa68e]",
  amber: "bg-[#b7791f] dark:bg-[#d69e2e]",
  rose: "bg-[#9b2c2c] dark:bg-[#e57373]",
  slate: "bg-[#5a5955] dark:bg-[#9a9b96]",
};

export const KpiCard: React.FC<KpiCardProps> = ({ label, value, subtitle, accent = "blue" }) => (
  <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-5 transition-colors">
    <div className="flex items-center justify-between gap-2">
      <p className="text-[13px] font-medium text-[var(--p-muted)]">{label}</p>
      <span className={`w-2 h-2 rounded-full shrink-0 ${DOT_MAP[accent]}`} aria-hidden="true" />
    </div>
    <p
      className={`mt-2.5 font-medium tracking-[-0.03em] font-mono tabular-nums text-[var(--p-ink)] ${
        value.length > 16 ? "text-[17px] sm:text-[19px] break-words leading-snug" : "text-2xl sm:text-[28px]"
      }`}
    >
      {value}
    </p>
    {subtitle && (
      <p className="mt-2 text-[13px] leading-snug text-[var(--p-muted)] border-t border-[var(--p-hairline)] pt-2">
        {subtitle}
      </p>
    )}
  </div>
);
