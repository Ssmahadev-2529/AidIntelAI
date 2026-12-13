import React from "react";
import { AlertTriangle, Inbox, Loader2 } from "lucide-react";

export const LoadingState: React.FC<{ label?: string }> = ({ label = "Loading verified IATI analytics..." }) => (
  <div className="flex items-center justify-center gap-3 rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-10 text-[14px] text-[var(--p-muted)]">
    <Loader2 className="h-5 w-5 animate-spin text-[var(--p-accent)]" />
    <span>{label}</span>
  </div>
);

export const ErrorState: React.FC<{ message: string }> = ({ message }) => (
  <div className="flex items-start gap-3 rounded-[8px] border border-[#9b2c2c]/30 bg-[#9b2c2c]/5 dark:bg-[#9b2c2c]/15 p-4 text-[14px] text-[#9b2c2c] dark:text-[#e57373]">
    <AlertTriangle className="h-5 w-5 shrink-0 mt-0.5" />
    <div>
      <p className="font-medium">API request failed</p>
      <p className="mt-0.5 text-[13px] opacity-90">{message}</p>
    </div>
  </div>
);

export const EmptyState: React.FC<{ message?: string }> = ({
  message = "No verified records match the active filter combination.",
}) => (
  <div className="flex flex-col items-center justify-center gap-2 rounded-[8px] border border-dashed border-[var(--p-hairline-strong)] bg-[var(--p-surface)] p-10 text-center text-[14px] text-[var(--p-muted)]">
    <Inbox className="h-7 w-7 text-[var(--p-muted)]" />
    <p>{message}</p>
  </div>
);
