"use client";

import { ChevronLeft, ChevronRight } from "lucide-react";

const JOBS_PER_PAGE = 6;

export function paginateJobs<T>(items: T[], page: number, perPage = JOBS_PER_PAGE) {
  const totalPages = Math.max(1, Math.ceil(items.length / perPage));
  const safePage = Math.min(Math.max(1, page), totalPages);
  const start = (safePage - 1) * perPage;
  return {
    items: items.slice(start, start + perPage),
    page: safePage,
    totalPages,
    totalItems: items.length,
    startIndex: items.length ? start + 1 : 0,
    endIndex: Math.min(start + perPage, items.length),
    perPage,
  };
}

export function JobPagination({
  page,
  totalPages,
  totalItems,
  startIndex,
  endIndex,
  onPageChange,
}: {
  page: number;
  totalPages: number;
  totalItems: number;
  startIndex: number;
  endIndex: number;
  onPageChange: (page: number) => void;
}) {
  if (totalItems <= JOBS_PER_PAGE) return null;

  const pages = buildPageNumbers(page, totalPages);

  return (
    <div className="mt-6 flex flex-col gap-4 border-t border-hp-border pt-6 sm:flex-row sm:items-center sm:justify-between">
      <p className="text-sm text-hp-muted">
        Showing {startIndex}–{endIndex} of {totalItems} jobs
      </p>
      <nav className="flex flex-wrap items-center gap-2" aria-label="Job list pagination">
        <PageButton disabled={page <= 1} onClick={() => onPageChange(page - 1)} aria-label="Previous page">
          <ChevronLeft className="h-4 w-4" />
        </PageButton>
        {pages.map((item, index) =>
          item === "..." ? (
            <span key={`ellipsis-${index}`} className="px-2 text-sm text-hp-faint">
              …
            </span>
          ) : (
            <PageButton key={item} active={item === page} onClick={() => onPageChange(item)} aria-label={`Page ${item}`}>
              {item}
            </PageButton>
          ),
        )}
        <PageButton disabled={page >= totalPages} onClick={() => onPageChange(page + 1)} aria-label="Next page">
          <ChevronRight className="h-4 w-4" />
        </PageButton>
      </nav>
    </div>
  );
}

function PageButton({
  children,
  active,
  disabled,
  onClick,
  "aria-label": ariaLabel,
}: {
  children: React.ReactNode;
  active?: boolean;
  disabled?: boolean;
  onClick: () => void;
  "aria-label"?: string;
}) {
  return (
    <button
      type="button"
      aria-label={ariaLabel}
      aria-current={active ? "page" : undefined}
      disabled={disabled}
      onClick={onClick}
      className={`inline-flex h-9 min-w-9 items-center justify-center rounded-xl px-3 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-40 ${
        active
          ? "bg-hp-accent text-white shadow-lg shadow-hp"
          : "border border-hp-border bg-hp-surface-strong text-hp-text-secondary hover:bg-hp-surface"
      }`}
    >
      {children}
    </button>
  );
}

function buildPageNumbers(current: number, total: number): Array<number | "..."> {
  if (total <= 7) {
    return Array.from({ length: total }, (_, index) => index + 1);
  }
  const pages: Array<number | "..."> = [1];
  if (current > 3) pages.push("...");
  for (let page = Math.max(2, current - 1); page <= Math.min(total - 1, current + 1); page += 1) {
    pages.push(page);
  }
  if (current < total - 2) pages.push("...");
  pages.push(total);
  return pages;
}

export { JOBS_PER_PAGE };
