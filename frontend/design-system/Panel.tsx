import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

export interface PanelProps {
  children: ReactNode;
  className?: string;
  padding?: "sm" | "md" | "lg";
  raised?: boolean;
}

const pads = { sm: "p-4", md: "p-6", lg: "p-8" } as const;

export function Panel({ children, className, padding = "md", raised }: PanelProps) {
  return (
    <div className={cn(raised ? "panel-raised" : "glass-card", pads[padding], className)}>{children}</div>
  );
}

export interface CommandCenterCardProps {
  question: string;
  answer: string;
  icon?: ReactNode;
  className?: string;
}

export function CommandCenterCard({ question, answer, icon, className }: CommandCenterCardProps) {
  return (
    <div className={cn("rounded-2xl border border-surface-border bg-[var(--color-surface-overlay)] p-4", className)}>
      <div className="flex items-start gap-3">
        {icon && <div className="icon-well mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg">{icon}</div>}
        <div className="min-w-0">
          <p className="text-sm font-medium text-accent-light">{question}</p>
          <p className="mt-2 text-sm leading-6 text-muted">{answer}</p>
        </div>
      </div>
    </div>
  );
}
