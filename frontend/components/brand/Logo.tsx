import Image from "next/image";
import { cn } from "@/lib/utils";
import { APP_NAME, COMPANY_NAME, LOGO_PATH } from "@/design-system/tokens";

export interface LogoProps {
  variant?: "full" | "compact" | "icon";
  showProductName?: boolean;
  className?: string;
}

const sizes = {
  full: { w: 40, h: 40 },
  compact: { w: 28, h: 28 },
  icon: { w: 24, h: 24 },
} as const;

export function Logo({ variant = "compact", showProductName = true, className }: LogoProps) {
  const size = sizes[variant];
  return (
    <div className={cn("flex items-center gap-3", className)}>
      <Image
        src={LOGO_PATH}
        alt={COMPANY_NAME}
        width={size.w}
        height={size.h}
        className="rounded-full"
        priority
      />
      {showProductName && (
        <div className="min-w-0 leading-tight">
          <div className="flex items-center gap-1.5 text-sm font-semibold tracking-[-0.02em] text-foreground">
            <span>{COMPANY_NAME}</span>
            <span className="text-subtle">/</span>
            <span>{APP_NAME}</span>
          </div>
          {variant === "full" && (
            <p className="text-xs text-muted">Your Personal AI Career Engineer</p>
          )}
        </div>
      )}
    </div>
  );
}
