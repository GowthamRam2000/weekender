"use client";

import { createContext, useContext, useEffect, useState, ReactNode } from "react";

export type ThemeMode = "light" | "dark";
export type ThemeStyle = "material-expressive" | "liquid-glass";

interface ThemeContextType {
  mode: ThemeMode;
  style: ThemeStyle;
  setMode: (mode: ThemeMode) => void;
  setStyle: (style: ThemeStyle) => void;
  toggleMode: () => void;
}

const ThemeContext = createContext<ThemeContextType>({
  mode: "dark",
  style: "material-expressive",
  setMode: () => {},
  setStyle: () => {},
  toggleMode: () => {},
});

const STORAGE_KEY = "40ai-theme-preference";
const FIRST_VISIT_KEY = "40ai-first-visit";

function getInitialTheme(): { mode: ThemeMode; style: ThemeStyle } {
  if (typeof window === "undefined") return { mode: "dark", style: "material-expressive" };
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) return JSON.parse(stored);
  } catch {
    // ignore
  }
  // Default to dark mode with material expressive
  return { mode: "dark", style: "material-expressive" };
}

export function ThemeProvider({ children }: { children: ReactNode }) {
  const [mode, setModeState] = useState<ThemeMode>(() => getInitialTheme().mode);
  const [style, setStyleState] = useState<ThemeStyle>(() => getInitialTheme().style);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
    const root = document.documentElement;
    root.classList.remove("light", "dark", "theme-material-expressive", "theme-liquid-glass");
    root.classList.add(mode);
    root.classList.add(`theme-${style}`);
    localStorage.setItem(STORAGE_KEY, JSON.stringify({ mode, style }));
  }, [mode, style]);

  const setMode = (m: ThemeMode) => setModeState(m);
  const setStyle = (s: ThemeStyle) => setStyleState(s);
  const toggleMode = () => setModeState((prev) => (prev === "dark" ? "light" : "dark"));

  return (
    <ThemeContext.Provider value={{ mode, style, setMode, setStyle, toggleMode }}>
      {children}
    </ThemeContext.Provider>
  );
}

export function useTheme() {
  return useContext(ThemeContext);
}

export function useFirstVisit(): boolean {
  const [isFirst] = useState(() => {
    if (typeof window === "undefined") return false;
    return !localStorage.getItem(FIRST_VISIT_KEY);
  });
  return isFirst;
}

export function markVisited() {
  if (typeof window !== "undefined") {
    localStorage.setItem(FIRST_VISIT_KEY, "true");
  }
}
