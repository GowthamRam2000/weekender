"use client";

import { useEffect, useState } from "react";
import { Sun, Moon, Sparkles, Droplets } from "lucide-react";
import { useTheme } from "./ThemeProvider";
import { motion, AnimatePresence } from "framer-motion";

export function ThemeToggle() {
  const { mode, style, toggleMode, setStyle } = useTheme();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  // Prevent hydration mismatch by rendering a placeholder during SSR
  if (!mounted) {
    return (
      <div className="flex items-center gap-2">
        <div className="flex items-center rounded-full p-1 gap-1" style={{ backgroundColor: "hsl(var(--muted))" }}>
          <div className="w-8 h-8 rounded-full" />
          <div className="w-8 h-8 rounded-full" />
        </div>
        <div className="w-9 h-9 rounded-full" style={{ backgroundColor: "hsl(var(--muted))" }} />
      </div>
    );
  }

  return (
    <div className="flex items-center gap-2">
      {/* Style Toggle */}
      <div className="flex items-center rounded-full p-1 gap-1" style={{ backgroundColor: "hsl(var(--muted))" }}>
        <button
          onClick={() => setStyle("material-expressive")}
          className={`relative p-2 rounded-full transition-all ${
            style === "material-expressive" ? "shadow-md" : "opacity-50 hover:opacity-80"
          }`}
          style={{
            backgroundColor: style === "material-expressive" ? "hsl(var(--accent))" : "transparent",
          }}
          title="Material 3 Expressive"
        >
          <Sparkles className="w-4 h-4" style={{ color: "hsl(var(--accent-foreground))" }} />
        </button>
        <button
          onClick={() => setStyle("liquid-glass")}
          className={`relative p-2 rounded-full transition-all ${
            style === "liquid-glass" ? "shadow-md" : "opacity-50 hover:opacity-80"
          }`}
          style={{
            backgroundColor: style === "liquid-glass" ? "hsl(var(--accent))" : "transparent",
          }}
          title="Liquid Glass"
        >
          <Droplets className="w-4 h-4" style={{ color: "hsl(var(--accent-foreground))" }} />
        </button>
      </div>

      {/* Mode Toggle */}
      <button
        onClick={toggleMode}
        className="relative p-2.5 rounded-full transition-all hover:scale-110 active:scale-95"
        style={{ backgroundColor: "hsl(var(--muted))" }}
        title={mode === "dark" ? "Switch to light mode" : "Switch to dark mode"}
      >
        <AnimatePresence mode="wait" initial={false}>
          {mode === "dark" ? (
            <motion.div
              key="moon"
              initial={{ rotate: -90, opacity: 0, scale: 0.5 }}
              animate={{ rotate: 0, opacity: 1, scale: 1 }}
              exit={{ rotate: 90, opacity: 0, scale: 0.5 }}
              transition={{ duration: 0.2 }}
            >
              <Moon className="w-4 h-4" style={{ color: "hsl(var(--foreground))" }} />
            </motion.div>
          ) : (
            <motion.div
              key="sun"
              initial={{ rotate: 90, opacity: 0, scale: 0.5 }}
              animate={{ rotate: 0, opacity: 1, scale: 1 }}
              exit={{ rotate: -90, opacity: 0, scale: 0.5 }}
              transition={{ duration: 0.2 }}
            >
              <Sun className="w-4 h-4" style={{ color: "hsl(var(--foreground))" }} />
            </motion.div>
          )}
        </AnimatePresence>
      </button>
    </div>
  );
}
