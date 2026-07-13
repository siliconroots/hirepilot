"use client";

import { UploadCloud } from "lucide-react";

export function ResetOnboardingButton() {
  return (
    <a
      href="/?onboarding=1"
      className="inline-flex items-center gap-2 rounded-full border border-hp-border bg-hp-surface px-4 py-2 text-sm text-hp-text-secondary transition hover:bg-hp-surface-strong"
    >
      <UploadCloud className="h-4 w-4" />
      Update resume
    </a>
  );
}
