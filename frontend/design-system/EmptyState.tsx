import type { ReactNode } from "react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/Button";

export interface EmptyStateProps {
  icon?: ReactNode;
  title: string;
  description?: string;
  action?: { label: string; onClick: () => void };
  className?: string;
  compact?: boolean;
}

export function EmptyState({ icon, title, description, action, className, compact }: EmptyStateProps) {
  return (
    <div
      className={cn(
        "flex flex-col items-center justify-center rounded-2xl border border-dashed border-surface-border",
        "bg-gradient-to-b from-[var(--color-surface-overlay)] to-transparent text-center",
        compact ? "px-6 py-10" : "px-8 py-14",
        className,
      )}
    >
      {icon && (
        <div className="mb-5 rounded-2xl bg-accent/10 p-5 text-accent-light ring-1 ring-accent/20">{icon}</div>
      )}
      <h3 className="text-lg font-semibold tracking-tight text-foreground">{title}</h3>
      {description && <p className="mt-2 max-w-md text-sm leading-relaxed text-muted">{description}</p>}
      {action && (
        <div className="mt-6">
          <Button type="button" variant="primary" size="sm" onClick={action.onClick}>
            {action.label}
          </Button>
        </div>
      )}
    </div>
  );
}
