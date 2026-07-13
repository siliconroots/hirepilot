import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        ink: "#111827",
        accent: "#1D4ED8",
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
      boxShadow: {
        hp: "0 25px 50px -12px var(--hp-shadow)",
      },
    },
  },
  plugins: [],
};

export default config;
