export type ThemeMode = "dark" | "light";

export const THEME_STORAGE_KEY = "hirepilot-theme";

export function getStoredTheme(): ThemeMode {
  if (typeof window === "undefined") return "dark";
  const stored = window.localStorage.getItem(THEME_STORAGE_KEY);
  return stored === "light" ? "light" : "dark";
}

export function applyTheme(mode: ThemeMode) {
  const root = document.documentElement;
  root.classList.remove("dark", "light");
  root.classList.add(mode);
  window.localStorage.setItem(THEME_STORAGE_KEY, mode);
}
