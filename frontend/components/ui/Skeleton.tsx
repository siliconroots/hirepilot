import { cn } from "@/lib/utils";

export function Skeleton({ className }: { className?: string }) {
  return (
    <div
      className={cn(
        "animate-shimmer rounded-md bg-gradient-to-r from-[var(--color-hover)] via-white/10 to-[var(--color-hover)] bg-[length:200%_100%]",
        className,
      )}
      aria-hidden
    />
  );
}
