import { cn } from "@/lib/utils";

export type StatusTone = "ok" | "warn" | "danger" | "neutral" | "info";

const tones: Record<StatusTone, string> = {
  ok: "bg-emerald-400",
  warn: "bg-amber-400",
  danger: "bg-rose-400",
  neutral: "bg-slate-400",
  info: "bg-accent-light",
};

export function StatusDot({ tone = "neutral", className }: { tone?: StatusTone; className?: string }) {
  return <span className={cn("inline-block h-2 w-2 rounded-full", tones[tone], className)} aria-hidden />;
}

export function StatusIndicator({
  label,
  tone = "neutral",
  className,
}: {
  label: string;
  tone?: StatusTone;
  className?: string;
}) {
  return (
    <span className={cn("inline-flex items-center gap-2 text-xs text-muted", className)}>
      <StatusDot tone={tone} />
      {label}
    </span>
  );
}
