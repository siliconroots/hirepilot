import type { HTMLAttributes, ReactNode } from "react";
import { cn } from "@/lib/utils";

export interface CardProps extends HTMLAttributes<HTMLDivElement> {
  children: ReactNode;
  glow?: boolean;
  padding?: "none" | "sm" | "md" | "lg";
}

const pads = { none: "", sm: "p-4", md: "p-6", lg: "p-8" } as const;

export function Card({ children, className, glow, padding = "md", ...props }: CardProps) {
  return (
    <div className={cn("glass-card", pads[padding], glow && "glow-border", className)} {...props}>
      {children}
    </div>
  );
}
