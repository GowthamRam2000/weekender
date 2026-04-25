"use client";

import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Palette, Sparkles, Droplets, X, Monitor, Sun, Moon } from "lucide-react";
import { useTheme, ThemeMode, ThemeStyle, markVisited } from "./ThemeProvider";

export function ThemeSelector({ onClose }: { onClose: () => void }) {
  const { mode, style, setMode, setStyle } = useTheme();
  const [step, setStep] = useState<"style" | "mode">("style");

  useEffect(() => {
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = "";
    };
  }, []);

  const handleStyleSelect = (s: ThemeStyle) => {
    setStyle(s);
    setStep("mode");
  };

  const handleModeSelect = (m: ThemeMode) => {
    setMode(m);
    markVisited();
    onClose();
  };

  const handleClose = () => {
    markVisited();
    onClose();
  };

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 z-[100] flex items-center justify-center p-4"
        style={{ backgroundColor: "rgba(0,0,0,0.6)", backdropFilter: "blur(8px)" }}
      >
        <motion.div
          initial={{ scale: 0.9, opacity: 0, y: 20 }}
          animate={{ scale: 1, opacity: 1, y: 0 }}
          exit={{ scale: 0.9, opacity: 0, y: 20 }}
          transition={{ type: "spring", damping: 25, stiffness: 300 }}
          className="relative w-full max-w-lg overflow-hidden rounded-3xl border shadow-2xl"
          style={{
            backgroundColor: "hsl(var(--card))",
            borderColor: "hsl(var(--border))",
          }}
        >
          {/* Header */}
          <div className="relative px-8 pt-8 pb-4">
            <button
              onClick={handleClose}
              className="absolute right-4 top-4 p-2 rounded-full hover:bg-white/10 transition-colors"
            >
              <X className="w-5 h-5" style={{ color: "hsl(var(--muted-foreground))" }} />
            </button>
            <div className="flex items-center gap-3 mb-2">
              <div
                className="p-2.5 rounded-xl"
                style={{ backgroundColor: "hsl(var(--accent))" }}
              >
                <Palette className="w-6 h-6" style={{ color: "hsl(var(--accent-foreground))" }} />
              </div>
              <h2 className="text-2xl font-bold" style={{ color: "hsl(var(--foreground))" }}>
                Choose Your Experience
              </h2>
            </div>
            <p style={{ color: "hsl(var(--muted-foreground))" }}>
              {step === "style"
                ? "Select a visual style for 40AI Legal"
                : "Choose your preferred color mode"}
            </p>
          </div>

          {/* Content */}
          <div className="px-8 pb-8">
            <AnimatePresence mode="wait">
              {step === "style" ? (
                <motion.div
                  key="style"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 20 }}
                  className="grid grid-cols-1 sm:grid-cols-2 gap-4"
                >
                  <StyleCard
                    title="Material 3 Expressive"
                    description="Vibrant colors, bold shapes, and dynamic elevation. A playful yet professional feel."
                    icon={Sparkles}
                    gradient="from-violet-500 via-fuchsia-500 to-amber-500"
                    selected={style === "material-expressive"}
                    onClick={() => handleStyleSelect("material-expressive")}
                  />
                  <StyleCard
                    title="Liquid Glass"
                    description="Translucent layers, light refraction, and frosted depth. Premium and immersive."
                    icon={Droplets}
                    gradient="from-cyan-400 via-blue-400 to-indigo-500"
                    selected={style === "liquid-glass"}
                    onClick={() => handleStyleSelect("liquid-glass")}
                  />
                </motion.div>
              ) : (
                <motion.div
                  key="mode"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 20 }}
                  className="grid grid-cols-1 sm:grid-cols-3 gap-4"
                >
                  <ModeCard
                    mode="system"
                    title="System"
                    icon={Monitor}
                    selected={false}
                    onClick={() => handleModeSelect("dark")}
                  />
                  <ModeCard
                    mode="light"
                    title="Light"
                    icon={Sun}
                    selected={mode === "light"}
                    onClick={() => handleModeSelect("light")}
                  />
                  <ModeCard
                    mode="dark"
                    title="Dark"
                    icon={Moon}
                    selected={mode === "dark"}
                    onClick={() => handleModeSelect("dark")}
                  />
                </motion.div>
              )}
            </AnimatePresence>

            {step === "mode" && (
              <motion.button
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                onClick={() => setStep("style")}
                className="mt-4 text-sm hover:underline"
                style={{ color: "hsl(var(--muted-foreground))" }}
              >
                ← Back to style selection
              </motion.button>
            )}
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}

function StyleCard({
  title,
  description,
  icon: Icon,
  gradient,
  selected,
  onClick,
}: {
  title: string;
  description: string;
  icon: typeof Sparkles;
  gradient: string;
  selected: boolean;
  onClick: () => void;
}) {
  return (
    <motion.button
      whileHover={{ scale: 1.03 }}
      whileTap={{ scale: 0.97 }}
      onClick={onClick}
      className={`relative flex flex-col items-start gap-3 p-5 rounded-2xl border-2 text-left transition-all overflow-hidden ${
        selected ? "border-indigo-400 ring-2 ring-indigo-400/30" : "border-transparent hover:border-white/20"
      }`}
      style={{ backgroundColor: "hsl(var(--muted))" }}
    >
      <div className={`absolute inset-0 opacity-10 bg-gradient-to-br ${gradient}`} />
      <div className="relative">
        <div className={`p-2.5 rounded-xl bg-gradient-to-br ${gradient} mb-1`}>
          <Icon className="w-5 h-5 text-white" />
        </div>
        <h3 className="font-semibold text-base mb-1" style={{ color: "hsl(var(--foreground))" }}>
          {title}
        </h3>
        <p className="text-sm leading-relaxed" style={{ color: "hsl(var(--muted-foreground))" }}>
          {description}
        </p>
      </div>
    </motion.button>
  );
}

function ModeCard({
  mode,
  title,
  icon: Icon,
  selected,
  onClick,
}: {
  mode: string;
  title: string;
  icon: typeof Sun;
  selected: boolean;
  onClick: () => void;
}) {
  return (
    <motion.button
      whileHover={{ scale: 1.05 }}
      whileTap={{ scale: 0.95 }}
      onClick={onClick}
      className={`flex flex-col items-center gap-3 p-5 rounded-2xl border-2 transition-all ${
        selected ? "border-indigo-400 ring-2 ring-indigo-400/30 bg-indigo-500/10" : "border-transparent hover:border-white/20"
      }`}
      style={{ backgroundColor: "hsl(var(--muted))" }}
    >
      <Icon className="w-8 h-8" style={{ color: "hsl(var(--foreground))" }} />
      <span className="font-medium text-sm" style={{ color: "hsl(var(--foreground))" }}>
        {title}
      </span>
    </motion.button>
  );
}
