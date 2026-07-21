import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./design-system/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        surface: {
          DEFAULT: "var(--color-surface)",
          raised: "var(--color-surface-raised)",
          overlay: "var(--color-surface-overlay)",
          border: "var(--color-surface-border)",
        },
        accent: {
          DEFAULT: "#007BFF",
          light: "#00C2FF",
          dark: "#0056b3",
          glow: "rgba(0, 194, 255, 0.15)",
        },
        brand: {
          silver: "#B0B0B0",
          cyan: "#00C2FF",
          blue: "#007BFF",
          purple: "#8b5cf6",
        },
        ink: "#111827",
        hp: {
          bg: "var(--hp-bg)",
          text: "var(--hp-text)",
          "text-secondary": "var(--hp-text-secondary)",
          muted: "var(--hp-text-muted)",
          faint: "var(--hp-text-faint)",
          surface: "var(--hp-surface)",
          "surface-strong": "var(--hp-surface-strong)",
          "surface-input": "var(--hp-surface-input)",
          border: "var(--hp-border)",
          accent: "var(--hp-accent)",
          "accent-hover": "var(--hp-accent-hover)",
          "accent-soft": "var(--hp-accent-soft)",
          "accent-text": "var(--hp-accent-text)",
          "success-soft": "var(--hp-success-soft)",
          "success-text": "var(--hp-success-text)",
          "warning-soft": "var(--hp-warning-soft)",
          "warning-text": "var(--hp-warning-text)",
        },
      },
      fontFamily: {
        sans: ["Poppins", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      boxShadow: {
        glow: "var(--shadow-glow)",
        "glow-lg": "0 0 40px rgba(0, 123, 255, 0.2)",
        card: "var(--shadow-card)",
        hp: "0 25px 50px -12px var(--hp-shadow)",
      },
      borderRadius: {
        "ds-sm": "var(--radius-sm)",
        "ds-md": "var(--radius-md)",
        "ds-lg": "var(--radius-lg)",
        "ds-xl": "var(--radius-xl)",
        "ds-2xl": "var(--radius-2xl)",
      },
      backgroundImage: {
        "gradient-card":
          "linear-gradient(135deg, rgba(0, 123, 255, 0.08) 0%, rgba(0, 194, 255, 0.04) 100%)",
      },
      keyframes: {
        shimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
      },
      animation: {
        shimmer: "shimmer 1.8s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};

export default config;
