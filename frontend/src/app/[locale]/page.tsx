"use client";

import { useState, useEffect } from "react";
import { useParams } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { Shield, FileText, Zap, Globe, ArrowRight, ChevronDown, Scale, Gavel, BookOpen } from "lucide-react";
import Link from "next/link";
import { useAuth } from "@/components/AuthProvider";
import { useTheme, useFirstVisit } from "@/components/ThemeProvider";
import { ThemeSelector } from "@/components/ThemeSelector";
import { ThemeToggle } from "@/components/ThemeToggle";

export default function LandingPage() {
  const params = useParams();
  const locale = (params.locale as string) || "en";
  const { user, signInWithGoogle } = useAuth();
  const { style } = useTheme();
  const isFirstVisit = useFirstVisit();
  const [showThemeSelector, setShowThemeSelector] = useState(false);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    if (isFirstVisit) {
      const timer = setTimeout(() => setShowThemeSelector(true), 800);
      return () => clearTimeout(timer);
    }
  }, [isFirstVisit]);

  const isLiquidGlass = mounted && style === "liquid-glass";

  return (
    <div
      className="min-h-screen overflow-hidden transition-colors duration-500"
      style={{
        backgroundColor: "hsl(var(--background))",
        color: "hsl(var(--foreground))",
      }}
    >
      {/* Animated background */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div
          className="absolute inset-0 bg-animated-mesh opacity-60"
        />
        <div className="absolute top-20 left-10 w-72 h-72 rounded-full blur-3xl animate-pulse-glow"
          style={{ backgroundColor: "hsl(var(--primary) / 0.15)" }}
        />
        <div className="absolute bottom-20 right-10 w-96 h-96 rounded-full blur-3xl animate-pulse-glow"
          style={{ backgroundColor: "hsl(var(--accent) / 0.12)", animationDelay: "2s" }}
        />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] rounded-full blur-3xl animate-pulse-glow"
          style={{ backgroundColor: "hsl(var(--india-blue) / 0.08)", animationDelay: "1s" }}
        />
      </div>

      {/* Navigation */}
      <nav className={`relative z-10 flex items-center justify-between px-6 py-5 max-w-7xl mx-auto ${isLiquidGlass ? 'liquid-glass rounded-b-2xl mx-4 mt-0 sm:mx-auto' : ''}`}>
        <div className="flex items-center gap-3">
          <div className="relative">
            <div className="absolute inset-0 rounded-xl blur-lg opacity-40"
              style={{ backgroundColor: "hsl(var(--primary))" }}
            />
            <Shield className="w-8 h-8 relative" style={{ color: "hsl(var(--primary))" }} />
          </div>
          <span className="text-xl font-bold tracking-tight font-[family-name:var(--font-display)]">
            40AI Legal
          </span>
        </div>
        <div className="flex items-center gap-4">
          <Link
            href={`/${locale}/about`}
            className="text-sm font-medium transition-opacity hover:opacity-70 hidden sm:block"
            style={{ color: "hsl(var(--muted-foreground))" }}
          >
            About
          </Link>
          <ThemeToggle />
          {user ? (
            <Link
              href={`/${locale}/dashboard`}
              className="btn-secondary"
            >
              Dashboard
            </Link>
          ) : (
            <button
              onClick={signInWithGoogle}
              className="btn-primary"
            >
              Sign In
            </button>
          )}
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative z-10 max-w-7xl mx-auto px-6 pt-16 pb-24">
        <div className="text-center max-w-4xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <span
              className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full text-sm font-medium mb-8 border"
              style={{
                backgroundColor: "hsl(var(--primary) / 0.1)",
                borderColor: "hsl(var(--primary) / 0.2)",
                color: "hsl(var(--primary))",
              }}
            >
              <Zap className="w-4 h-4" />
              Powered by Sarvam 105B — Built for India
            </span>
          </motion.div>

          <motion.h1
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.1 }}
            className="text-5xl md:text-7xl font-extrabold tracking-tight leading-[1.1] mb-6 font-[family-name:var(--font-display)]"
          >
            Your{" "}
            <span className="gradient-text-india">AI Legal Team</span>
            <br />
            on Autopilot
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.2 }}
            className="text-lg md:text-xl max-w-2xl mx-auto mb-10"
            style={{ color: "hsl(var(--muted-foreground))" }}
          >
            Four specialist agents analyze your contracts in seconds. General Counsel,
            Corporate, IP, and Compliance — tuned for Indian law, working in parallel
            to surface risks, flag disagreements, and generate redlined PDFs.
          </motion.p>

          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.3 }}
            className="flex flex-col sm:flex-row items-center justify-center gap-4"
          >
            <Link
              href={user ? `/${locale}/dashboard` : "#"}
              onClick={!user ? signInWithGoogle : undefined}
              className="group btn-primary flex items-center gap-2 px-8 py-4 text-base"
            >
              Analyze Your Contract
              <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
            </Link>
            <span style={{ color: "hsl(var(--muted-foreground))" }} className="text-sm">
              Free to try • No credit card
            </span>
          </motion.div>
        </div>

        {/* Supported Documents Banner */}
        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.4 }}
          className={`mt-16 max-w-5xl mx-auto ${isLiquidGlass ? 'liquid-glass' : 'card-elevated'}`}
        >
          <div className="p-6 md:p-8">
            <div className="flex items-center gap-3 mb-6">
              <div className="p-2 rounded-lg" style={{ backgroundColor: "hsl(var(--accent) / 0.15)" }}>
                <BookOpen className="w-5 h-5" style={{ color: "hsl(var(--accent))" }} />
              </div>
              <h3 className="text-lg font-semibold font-[family-name:var(--font-display)]">
                Supports 15+ Indian Legal Document Types
              </h3>
            </div>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {[
                "Employment Contracts",
                "Rent Agreements",
                "Vendor Agreements",
                "NDAs & MNDAs",
                "Sale Deeds",
                "Power of Attorney",
                "Partnership Deeds",
                "MOUs & LOIs",
                "Service Agreements",
                "IP Assignment",
                "Franchise Agreements",
                "Loan Agreements",
              ].map((type) => (
                <div
                  key={type}
                  className="flex items-center gap-2 px-3 py-2 rounded-lg text-sm"
                  style={{
                    backgroundColor: "hsl(var(--surface-container-high))",
                    color: "hsl(var(--foreground))",
                  }}
                >
                  <FileText className="w-3.5 h-3.5 flex-shrink-0" style={{ color: "hsl(var(--muted-foreground))" }} />
                  {type}
                </div>
              ))}
            </div>
          </div>
        </motion.div>

        {/* Agent Cards */}
        <motion.div
          initial={{ opacity: 0, y: 50 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.5 }}
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mt-12"
        >
          {[
            {
              icon: Shield,
              name: "General Counsel",
              desc: "Holistic risk framing & strategic assessment under Indian Contract Act",
              gradient: "from-violet-500 to-purple-600",
            },
            {
              icon: Scale,
              name: "Corporate",
              desc: "Liability caps, indemnification, ROC compliance, and auto-renewal clauses",
              gradient: "from-blue-500 to-cyan-500",
            },
            {
              icon: Zap,
              name: "IP Specialist",
              desc: "Work-for-hire, licensing, ownership, and IPR Act cross-referencing",
              gradient: "from-amber-500 to-orange-500",
            },
            {
              icon: Gavel,
              name: "Compliance",
              desc: "DPDP Act 2023, RBI norms, SEBI, GST, and sectoral regulations",
              gradient: "from-emerald-500 to-teal-500",
            },
          ].map((agent, i) => (
            <motion.div
              key={agent.name}
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.6 + i * 0.1 }}
              whileHover={{ y: -6, scale: 1.02 }}
              className={`group relative p-6 rounded-2xl border cursor-default overflow-hidden transition-all duration-300 ${
                isLiquidGlass ? 'liquid-glass' : 'card-elevated'
              }`}
            >
              <div className={`absolute top-0 right-0 w-32 h-32 bg-gradient-to-br ${agent.gradient} opacity-10 rounded-bl-full`} />
              <div className={`p-2.5 rounded-xl bg-gradient-to-br ${agent.gradient} w-fit mb-4`}>
                <agent.icon className="w-6 h-6 text-white" />
              </div>
              <h3 className="font-semibold text-lg mb-2 font-[family-name:var(--font-display)]">{agent.name}</h3>
              <p className="text-sm" style={{ color: "hsl(var(--muted-foreground))" }}>{agent.desc}</p>
            </motion.div>
          ))}
        </motion.div>

        {/* Features */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 1, delay: 0.8 }}
          className="mt-32 text-center"
        >
          <h2 className="text-3xl md:text-4xl font-bold mb-4 font-[family-name:var(--font-display)]">
            How It Works
          </h2>
          <p className="mb-16" style={{ color: "hsl(var(--muted-foreground))" }}>
            From upload to redlined PDF in under a minute
          </p>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-4xl mx-auto">
            {[
              {
                step: "01",
                title: "Upload",
                desc: "Drop your PDF, DOCX, or text file. We support English, Hindi, Tamil, Telugu, and Bengali.",
              },
              {
                step: "02",
                title: "Analyze",
                desc: "Four AI agents review every clause in parallel, each with their own legal specialty tuned for India.",
              },
              {
                step: "03",
                title: "Review",
                desc: "Get a redlined PDF with risk ratings, rationales, and side-by-side disagreement views.",
              },
            ].map((item, i) => (
              <motion.div
                key={item.step}
                initial={{ opacity: 0, y: 30 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: 1 + i * 0.15 }}
                className="relative group"
              >
                <span
                  aria-hidden="true"
                  className="step-indicator"
                >
                  {item.step}
                </span>
                <div className={`p-6 rounded-2xl h-full ${isLiquidGlass ? 'liquid-glass' : 'card-elevated'}`}>
                  <h3 className="text-xl font-semibold mb-3 relative z-10 font-[family-name:var(--font-display)]">{item.title}</h3>
                  <p className="text-sm relative z-10" style={{ color: "hsl(var(--muted-foreground))" }}>{item.desc}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </motion.div>

        {/* Footer */}
        <motion.footer
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 1, delay: 1.2 }}
          className="mt-32 pt-8 text-center"
          style={{ borderTop: "1px solid hsl(var(--border))" }}
        >
          <p className="text-sm" style={{ color: "hsl(var(--muted-foreground))" }}>
            ⚠️ This is not legal advice. Always consult a licensed attorney before signing contracts.
          </p>
          <p className="text-xs mt-2" style={{ color: "hsl(var(--muted-foreground) / 0.6)" }}>
            Built with Sarvam 105B • Firebase • Next.js • LangGraph • Tuned for Indian Law
          </p>
        </motion.footer>
      </section>

      {/* Theme Selector Modal */}
      <AnimatePresence>
        {showThemeSelector && (
          <ThemeSelector onClose={() => setShowThemeSelector(false)} />
        )}
      </AnimatePresence>
    </div>
  );
}
