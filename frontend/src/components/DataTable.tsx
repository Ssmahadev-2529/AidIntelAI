import React from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";

export interface ColumnDef<T> {
  key: string;
  header: string;
  align?: "left" | "right" | "center";
  render: (row: T) => React.ReactNode;
}

interface DataTableProps<T> {
  columns: ColumnDef<T>[];
  rows: T[];
  rowKey: (row: T, idx: number) => string;
  onRowClick?: (row: T) => void;
  page?: number;
  totalPages?: number;
  totalItems?: number;
  onPageChange?: (nextPage: number) => void;
  emptyMessage?: string;
}

export function DataTable<T>({
  columns,
  rows,
  rowKey,
  onRowClick,
  page = 1,
  totalPages = 1,
  totalItems,
  onPageChange,
  emptyMessage = "No matching records found.",
}: DataTableProps<T>) {
  if (rows.length === 0) {
    return (
      <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] p-8 text-center text-sm text-[var(--p-muted)]">
        {emptyMessage}
      </div>
    );
  }

  return (
    <div className="rounded-[8px] border border-[var(--p-hairline)] bg-[var(--p-surface)] overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse text-[13px] sm:text-sm">
          <thead>
            <tr className="bg-[var(--p-surface-2)] border-b border-[var(--p-hairline)] text-[var(--p-muted)]">
              {columns.map((c) => (
                <th
                  key={c.key}
                  className={`px-4 py-3 font-medium text-[13px] whitespace-nowrap ${
                    c.align === "right" ? "text-right" : c.align === "center" ? "text-center" : "text-left"
                  }`}
                >
                  {c.header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-[var(--p-hairline)]">
            {rows.map((row, idx) => (
              <tr
                key={rowKey(row, idx)}
                onClick={onRowClick ? () => onRowClick(row) : undefined}
                className={`${
                  onRowClick
                    ? "cursor-pointer hover:bg-sage-50 dark:hover:bg-charcoal-700/60 transition-colors"
                    : "hover:bg-stonebg-100/70 dark:hover:bg-charcoal-850"
                }`}
              >
                {columns.map((c) => (
                  <td
                    key={c.key}
                    className={`px-4 py-3 text-[var(--p-ink)] ${
                      c.align === "right"
                        ? "text-right font-mono text-[13px] tabular-nums"
                        : c.align === "center"
                          ? "text-center"
                          : "text-left"
                    }`}
                  >
                    {c.render(row)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {onPageChange && totalPages > 1 && (
        <div className="flex items-center justify-between px-4 py-2.5 border-t border-[var(--p-hairline)] bg-[var(--p-surface-2)] text-[13px] text-[var(--p-muted)]">
          <span>
            Page <strong className="text-[var(--p-ink)] font-mono">{page}</strong> of{" "}
            <strong className="text-[var(--p-ink)] font-mono">{totalPages}</strong>
            {totalItems !== undefined ? ` (${totalItems.toLocaleString()} records)` : ""}
          </span>
          <div className="flex items-center gap-2">
            <button
              type="button"
              disabled={page <= 1}
              onClick={() => onPageChange(page - 1)}
              className="ts-btn inline-flex items-center gap-1 min-h-[36px] px-3 py-1 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)] disabled:opacity-40"
            >
              <ChevronLeft className="w-3.5 h-3.5" /> Prev
            </button>
            <button
              type="button"
              disabled={page >= totalPages}
              onClick={() => onPageChange(page + 1)}
              className="ts-btn inline-flex items-center gap-1 min-h-[36px] px-3 py-1 rounded-[4px] border border-[var(--p-hairline-strong)] bg-[var(--p-surface)] text-[var(--p-ink)] disabled:opacity-40"
            >
              Next <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
