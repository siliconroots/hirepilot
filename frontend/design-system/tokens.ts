/**
 * SiliconRoots design tokens for HirePilot.
 * Aligned with StackPilot so both products share one visual language.
 */
export const tokens = {
  radius: {
    sm: "var(--radius-sm)",
    md: "var(--radius-md)",
    lg: "var(--radius-lg)",
    xl: "var(--radius-xl)",
    "2xl": "var(--radius-2xl)",
    full: "9999px",
  },
  spacing: {
    xs: "var(--space-xs)",
    sm: "var(--space-sm)",
    md: "var(--space-md)",
    lg: "var(--space-lg)",
    xl: "var(--space-xl)",
    section: "var(--space-section)",
  },
  shadow: {
    card: "var(--shadow-card)",
    glow: "var(--shadow-glow)",
    sm: "var(--shadow-sm)",
    md: "var(--shadow-md)",
  },
  motion: {
    fast: "150ms",
    normal: "250ms",
    slow: "400ms",
  },
  brand: {
    accent: "#007BFF",
    accentLight: "#00C2FF",
    accentDark: "#0056b3",
    purple: "#8b5cf6",
    silver: "#B0B0B0",
  },
} as const;

export const LOGO_PATH = "/silicon-roots-logo.png";
export const APP_NAME = "HirePilot";
export const COMPANY_NAME = "SiliconRoots";
