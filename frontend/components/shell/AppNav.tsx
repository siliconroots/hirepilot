"use client";

import Link from "next/link";
import { ShieldCheck } from "lucide-react";
import { Logo } from "@/components/brand/Logo";
import { ThemeToggle } from "@/components/ThemeToggle";
import { ResetOnboardingButton } from "@/components/ResetOnboardingButton";
import { Badge } from "@/components/ui/Badge";

export function AppNav() {
  return (
    <nav className="hp-nav">
      <div className="flex min-w-0 items-center gap-4">
        <Logo variant="full" />
        <div className="hidden items-center gap-3 border-l border-surface-border pl-4 text-xs lg:flex">
          <Link
            href="https://siliconroots.github.io"
            className="text-muted transition-colors hover:text-foreground"
            target="_blank"
            rel="noopener noreferrer"
          >
            Ecosystem Home
          </Link>
          <span className="text-subtle">|</span>
          <Link
            href="https://github.com/siliconroots/stackpilot"
            className="text-muted transition-colors hover:text-foreground"
            target="_blank"
            rel="noopener noreferrer"
          >
            StackPilot
          </Link>
        </div>
      </div>
      <div className="flex shrink-0 items-center gap-2 sm:gap-3">
        <ResetOnboardingButton />
        <ThemeToggle />
        <Badge variant="info" className="hidden items-center gap-1 md:inline-flex">
          <ShieldCheck className="h-3 w-3" />
          You approve every apply
        </Badge>
      </div>
    </nav>
  );
}
