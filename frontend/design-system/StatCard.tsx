"use client";

import type { ReactNode } from "react";
import { motion } from "framer-motion";
import { TrendingDown, TrendingUp } from "lucide-react";
import { cn } from "@/lib/utils";

export interface StatCardChip {
  label: string;
  tone?: "ok" | "warn" | "neutral";
}

export interface StatCardProps {
  label: string;
  value: string | number | ReactNode;
  valueSuffix?: string;
  icon?: ReactNode;
  trend?: number;
  trendLabel?: string;
  subtitle?: string;
  chips?: StatCardChip[];
  loading?: boolean;
  accent?: "cyan" | "blue" | "purple" | "amber" | "emerald" | "rose";
  healthPercent?: number;
  className?: string;
}

const chipTone = {
  ok: "bg-emerald-500/15 text-emerald-400 ring-emerald-500/20",
  warn: "bg-amber-500/15 text-amber-400 ring-amber-500/20",
  neutral: "bg-[var(--color-chip)] text-[var(--color-text-muted)] ring-[var(--color-ring-subtle)]",
} as const;

const accents = {
  cyan: "border-t-cyan-500 dark:from-cyan-500/20",
  blue: "border-t-blue-500 dark:from-blue-500/20",
  purple: "border-t-violet-500 dark:from-purple-500/20",
  amber: "border-t-amber-500 dark:from-amber-500/20",
  emerald: "border-t-emerald-500 dark:from-emerald-500/20",
  rose: "border-t-rose-500 dark:from-rose-500/20",
} as const;

export function StatCard({
  label,
  value,
  valueSuffix,
  icon,
  trend,
  trendLabel = "vs prior",
  subtitle,
  chips,
  loading,
  accent = "blue",
  healthPercent,
  className,
}: StatCardProps) {
  if (loading) {
    return (
      <div
        className={cn(
          "relative min-h-[140px] overflow-hidden rounded-xl border border-surface-border bg-[var(--color-surface-raised)] p-5",
          className,
        )}
        aria-busy="true"
      >
        <div className="absolute inset-0 animate-shimmer bg-gradient-to-r from-transparent via-white/5 to-transparent bg-[length:200%_100%]" />
        <div className="mb-3 h-3 w-24 rounded bg-[var(--color-hover)]" />
        <div className="h-8 w-16 rounded bg-[var(--color-hover)]" />
      </div>
    );
  }

  return (
    <motion.div
      whileHover={{ y: -3, scale: 1.01 }}
      transition={{ type: "spring", stiffness: 400, damping: 28 }}
      className={cn(
        "group relative flex min-h-[140px] flex-col overflow-hidden rounded-xl border border-surface-border border-t-[3px] bg-[var(--color-surface-raised)] p-5 shadow-sm",
        "dark:border-t-0 dark:bg-gradient-to-br dark:to-transparent dark:shadow-none dark:backdrop-blur-sm dark:hover:shadow-glow",
        accents[accent],
        className,
      )}
    >
      <div className="relative flex flex-1 items-start justify-between gap-3">
        <div className="min-w-0 flex-1 space-y-1">
          <p className="text-[11px] font-semibold uppercase tracking-wide text-subtle">{label}</p>
          {subtitle && <p className="text-xs text-muted">{subtitle}</p>}
          <div className="flex flex-wrap items-baseline gap-x-2 pt-1">
            <p className="text-3xl font-bold tracking-tight text-foreground tabular-nums">{value}</p>
            {valueSuffix && <span className="text-sm font-medium text-muted">{valueSuffix}</span>}
          </div>
          {chips && chips.length > 0 && (
            <div className="mt-2 flex flex-wrap gap-1.5">
              {chips.map((chip) => (
                <span
                  key={chip.label}
                  className={cn(
                    "inline-flex rounded-md px-2 py-0.5 text-[11px] font-medium ring-1 ring-inset",
                    chipTone[chip.tone ?? "neutral"],
                  )}
                >
                  {chip.label}
                </span>
              ))}
            </div>
          )}
          {healthPercent !== undefined && (
            <div className="mt-3">
              <div className="mb-1 flex justify-between text-[10px] text-subtle">
                <span>Health</span>
                <span className="tabular-nums">{healthPercent}%</span>
              </div>
              <div className="h-1 overflow-hidden rounded-full bg-[var(--color-hover)]">
                <div
                  className={cn(
                    "h-full rounded-full",
                    healthPercent >= 80 ? "bg-emerald-500" : healthPercent >= 50 ? "bg-amber-500" : "bg-rose-500",
                  )}
                  style={{ width: `${healthPercent}%` }}
                />
              </div>
            </div>
          )}
          {trend !== undefined && (
            <p
              className={cn(
                "mt-2 inline-flex items-center gap-1 text-xs font-medium",
                trend >= 0 ? "text-emerald-400" : "text-rose-400",
              )}
            >
              {trend >= 0 ? <TrendingUp className="h-3.5 w-3.5" /> : <TrendingDown className="h-3.5 w-3.5" />}
              {trend >= 0 ? "+" : ""}
              {trend}% {trendLabel}
            </p>
          )}
        </div>
        {icon && <div className="icon-well flex h-9 w-9 shrink-0 items-center justify-center rounded-lg">{icon}</div>}
      </div>
    </motion.div>
  );
}
