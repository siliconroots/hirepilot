"use client";

import { UploadCloud } from "lucide-react";

export function ResetOnboardingButton() {
  return (
    <a
      href="/?onboarding=1"
      className="btn-secondary inline-flex items-center gap-2 rounded-full px-4 py-2 text-sm"
    >
      <UploadCloud className="h-4 w-4" />
      Update resume
    </a>
  );
}
