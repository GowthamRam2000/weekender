"use client";

import { useParams } from "next/navigation";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  Shield,
  ArrowLeft,
  Cpu,
  Globe,
  FileText,
  Zap,
  Scale,
  Gavel,
  BookOpen,
  Layers,
  GitBranch,
  MessageSquare,
  CheckCircle,
  Download,
  Sparkles,
  Code2,
  Database,
  Server,
  Cloud,
  Lock,
  Palette,
  Timer,
  IndianRupee,
} from "lucide-react";
import { useTheme } from "@/components/ThemeProvider";
import { ThemeToggle } from "@/components/ThemeToggle";

const TECH_STACK = [
  {
    category: "Frontend",
    icon: Palette,
    items: [
      { name: "Next.js 16", desc: "React framework with App Router & Turbopack" },
      { name: "TypeScript", desc: "Type-safe UI development" },
      { name: "Tailwind CSS", desc: "Utility-first styling with custom design tokens" },
      { name: "Framer Motion", desc: "Declarative animations and gestures" },
      { name: "next-intl", desc: "Internationalization for 5 languages" },
      { name: "Firebase Auth", desc: "Secure authentication with Google Sign-In" },
    ],
  },
  {
    category: "Backend",
    icon: Server,
    items: [
      { name: "FastAPI", desc: "High-performance Python async API framework" },
      { name: "LangGraph", desc: "State-machine orchestration for agent workflows" },
      { name: "Pydantic", desc: "Data validation and serialization" },
      { name: "Structlog", desc: "Structured logging with trace trees" },
    ],
  },
  {
    category: "AI / LLM",
    icon: Sparkles,
    items: [
      { name: "Sarvam 105B", desc: "India's largest indigenous LLM for legal reasoning" },
      { name: "Sarvam Vision", desc: "Document parsing and OCR for PDF/DOCX" },
      { name: "4 Specialist Agents", desc: "Parallel agent analysis with reconciliation" },
    ],
  },
  {
    category: "Cloud & Storage",
    icon: Cloud,
    items: [
      { name: "Firebase Storage", desc: "Secure document and PDF storage" },
      { name: "Firestore", desc: "NoSQL metadata and analysis results" },
      { name: "Vercel", desc: "Edge-deployed frontend with auto-scaling" },
      { name: "Cloud Run", desc: "Serverless backend container deployment" },
    ],
  },
];

const AGENT_PIPELINE = [
  {
    step: 1,
    title: "Upload",
    icon: FileText,
    desc: "User uploads a contract (PDF, DOCX, TXT) via drag-drop or file picker. Supports 5 languages.",
    color: "from-blue-500 to-cyan-500",
  },
  {
    step: 2,
    title: "Parse & Chunk",
    icon: Layers,
    desc: "Sarvam Vision extracts text and structure. ClauseChunker splits into semantic sections with Indian-law clause types.",
    color: "from-violet-500 to-purple-500",
  },
  {
    step: 3,
    title: "Classify",
    icon: GitBranch,
    desc: "Heuristic classifier detects doc type (rent, employment, NDA, etc.) and jurisdiction (India, US, UK, etc.) using 100+ multilingual keywords.",
    color: "from-amber-500 to-orange-500",
  },
  {
    step: 4,
    title: "4 Agents in Parallel",
    icon: Cpu,
    desc: "LangGraph spawns 4 specialist agents simultaneously, each analyzing all clauses through their legal lens.",
    color: "from-emerald-500 to-teal-500",
    agents: [
      { name: "General Counsel", icon: Shield, role: "Holistic risk framing & strategic assessment" },
      { name: "Corporate", icon: Scale, role: "Liability, indemnity, ROC compliance, auto-renewal" },
      { name: "IP Specialist", icon: Zap, role: "Work-for-hire, licensing, ownership, IPR Act" },
      { name: "Compliance", icon: Gavel, role: "DPDP 2023, RBI, SEBI, GST, labour laws" },
    ],
  },
  {
    step: 5,
    title: "Reconcile",
    icon: MessageSquare,
    desc: "ReconciliationEngine merges agent outputs, resolves disagreements with confidence-weighted voting, and flags conflicts for human review.",
    color: "from-rose-500 to-pink-500",
  },
  {
    step: 6,
    title: "Redline PDF",
    icon: Download,
    desc: "A professionally formatted redlined PDF is generated with risk ratings, rationales, and citations — delivered via signed URL.",
    color: "from-indigo-500 to-blue-500",
  },
];

export default function AboutPage() {
  const params = useParams();
  const locale = (params.locale as string) || "en";
  const { mode, style } = useTheme();
  const isLiquidGlass = style === "liquid-glass";

  return (
    <div
      className="min-h-screen transition-colors duration-500"
      style={{
        backgroundColor: "hsl(var(--background))",
        color: "hsl(var(--foreground))",
      }}
    >
      {/* Navigation */}
      <nav
        className={`sticky top-0 z-50 border-b ${isLiquidGlass ? "liquid-glass" : mode === "dark" ? "glass-dark" : "glass"}`}
        style={{ borderColor: "hsl(var(--border))" }}
      >
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <Link href={`/${locale}`} className="flex items-center gap-2">
            <Shield className="w-7 h-7" style={{ color: "hsl(var(--primary))" }} />
            <span className="text-lg font-bold font-[family-name:var(--font-display)]">40AI Legal</span>
          </Link>
          <div className="flex items-center gap-4">
            <ThemeToggle />
            <Link
              href={`/${locale}/dashboard`}
              className="btn-secondary text-sm px-4 py-2"
            >
              Dashboard
            </Link>
          </div>
        </div>
      </nav>

      <div className="max-w-6xl mx-auto px-6 py-16">
        {/* Hero */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7 }}
          className="text-center mb-20"
        >
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full text-sm font-medium mb-6 border"
            style={{
              backgroundColor: "hsl(var(--primary) / 0.1)",
              borderColor: "hsl(var(--primary) / 0.2)",
              color: "hsl(var(--primary))",
            }}
          >
            <Sparkles className="w-4 h-4" />
            Note Mate by Gowtham Ram
          </div>
          <h1 className="text-4xl md:text-6xl font-extrabold tracking-tight leading-[1.1] mb-6 font-[family-name:var(--font-display)]">
            Built for the{" "}
            <span className="gradient-text-india">AI Weekender</span>
            <br />
            Program by GrowthX
          </h1>
          <p className="text-lg md:text-xl max-w-2xl mx-auto" style={{ color: "hsl(var(--muted-foreground))" }}>
            An autonomous multi-agent legal analysis platform powered by Sarvam 105B,
            designed specifically for Indian contracts across 5 languages.
          </p>
        </motion.div>

        {/* Multi-Agent Pipeline Visual */}
        <motion.section
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.1 }}
          className="mb-24"
        >
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold mb-3 font-[family-name:var(--font-display)]">
              How the Multi-Agent System Works
            </h2>
            <p style={{ color: "hsl(var(--muted-foreground))" }}>
              From upload to redlined PDF in under 60 seconds
            </p>
          </div>

          <div className="relative">
            {/* Vertical connecting line */}
            <div
              className="absolute left-8 md:left-1/2 top-0 bottom-0 w-0.5 -translate-x-1/2 hidden md:block"
              style={{
                background: "linear-gradient(to bottom, hsl(var(--primary)), hsl(var(--accent)))",
                opacity: 0.3,
              }}
            />

            <div className="space-y-12">
              {AGENT_PIPELINE.map((stage, i) => (
                <motion.div
                  key={stage.step}
                  initial={{ opacity: 0, x: i % 2 === 0 ? -30 : 30 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.5, delay: 0.2 + i * 0.1 }}
                  className={`relative flex flex-col md:flex-row items-start gap-6 ${
                    i % 2 === 0 ? "md:flex-row" : "md:flex-row-reverse"
                  }`}
                >
                  {/* Step number / icon */}
                  <div className="flex-shrink-0 flex md:justify-center w-full md:w-1/2">
                    <div
                      className={`relative z-10 flex items-center gap-4 p-5 rounded-2xl border w-full max-w-md ${
                        isLiquidGlass ? "liquid-glass" : "card-elevated"
                      }`}
                      style={{ borderColor: "hsl(var(--border))" }}
                    >
                      <div
                        className={`flex-shrink-0 w-14 h-14 rounded-2xl bg-gradient-to-br ${stage.color} flex items-center justify-center shadow-lg`}
                      >
                        <stage.icon className="w-7 h-7 text-white" />
                      </div>
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <span
                            className="text-xs font-bold px-2 py-0.5 rounded-full"
                            style={{
                              backgroundColor: "hsl(var(--primary) / 0.1)",
                              color: "hsl(var(--primary))",
                            }}
                          >
                            STEP {stage.step}
                          </span>
                        </div>
                        <h3 className="font-semibold text-lg font-[family-name:var(--font-display)]">{stage.title}</h3>
                        <p className="text-sm mt-1" style={{ color: "hsl(var(--muted-foreground))" }}>
                          {stage.desc}
                        </p>
                      </div>
                    </div>
                  </div>

                  {/* Agent cards for step 4 */}
                  {stage.agents && (
                    <div className="w-full md:w-1/2 grid grid-cols-1 sm:grid-cols-2 gap-3">
                      {stage.agents.map((agent) => (
                        <motion.div
                          key={agent.name}
                          whileHover={{ y: -4, scale: 1.02 }}
                          className={`p-4 rounded-xl border ${isLiquidGlass ? "liquid-glass" : "card-elevated"}`}
                          style={{ borderColor: "hsl(var(--border))" }}
                        >
                          <div className="flex items-center gap-3 mb-2">
                            <div
                              className="w-9 h-9 rounded-lg flex items-center justify-center"
                              style={{ backgroundColor: "hsl(var(--primary) / 0.1)" }}
                            >
                              <agent.icon className="w-5 h-5" style={{ color: "hsl(var(--primary))" }} />
                            </div>
                            <h4 className="font-semibold text-sm">{agent.name}</h4>
                          </div>
                          <p className="text-xs" style={{ color: "hsl(var(--muted-foreground))" }}>
                            {agent.role}
                          </p>
                        </motion.div>
                      ))}
                    </div>
                  )}

                  {/* Empty spacer for non-agent steps */}
                  {!stage.agents && <div className="hidden md:block w-1/2" />}
                </motion.div>
              ))}
            </div>
          </div>
        </motion.section>

        {/* Architecture Diagram */}
        <motion.section
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.3 }}
          className="mb-24"
        >
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold mb-3 font-[family-name:var(--font-display)]">
              System Architecture
            </h2>
            <p style={{ color: "hsl(var(--muted-foreground))" }}>
              Cloud-native, serverless, and horizontally scalable
            </p>
          </div>

          <div
            className={`rounded-3xl border p-8 md:p-12 ${isLiquidGlass ? "liquid-glass" : "card-elevated"}`}
            style={{ borderColor: "hsl(var(--border))" }}
          >
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {/* Layer 1: Client */}
              <div className="space-y-4">
                <div className="flex items-center gap-2 mb-4">
                  <Globe className="w-5 h-5" style={{ color: "hsl(var(--primary))" }} />
                  <h3 className="font-semibold">Client Layer</h3>
                </div>
                <div className="space-y-3">
                  {["Next.js 16 App Router", "React 19 Server Components", "Tailwind CSS + Framer Motion", "Firebase Auth (Google Sign-In)"].map((item) => (
                    <div
                      key={item}
                      className="px-4 py-3 rounded-xl text-sm"
                      style={{
                        backgroundColor: "hsl(var(--surface-container-high))",
                        border: "1px solid hsl(var(--border))",
                      }}
                    >
                      {item}
                    </div>
                  ))}
                </div>
              </div>

              {/* Layer 2: API + AI */}
              <div className="space-y-4">
                <div className="flex items-center gap-2 mb-4">
                  <Server className="w-5 h-5" style={{ color: "hsl(var(--accent))" }} />
                  <h3 className="font-semibold">API + AI Layer</h3>
                </div>
                <div className="space-y-3">
                  {["FastAPI (Python 3.14)", "LangGraph State Machine", "Sarvam 105B LLM", "Sarvam Vision OCR", "4 Parallel Specialist Agents"].map((item) => (
                    <div
                      key={item}
                      className="px-4 py-3 rounded-xl text-sm"
                      style={{
                        backgroundColor: "hsl(var(--surface-container-high))",
                        border: "1px solid hsl(var(--border))",
                      }}
                    >
                      {item}
                    </div>
                  ))}
                </div>
              </div>

              {/* Layer 3: Data */}
              <div className="space-y-4">
                <div className="flex items-center gap-2 mb-4">
                  <Database className="w-5 h-5" style={{ color: "hsl(var(--india-green))" }} />
                  <h3 className="font-semibold">Data Layer</h3>
                </div>
                <div className="space-y-3">
                  {["Firebase Storage (PDFs)", "Firestore (metadata + results)", "Signed URLs (7-day expiry)", "1MB doc size protection"].map((item) => (
                    <div
                      key={item}
                      className="px-4 py-3 rounded-xl text-sm"
                      style={{
                        backgroundColor: "hsl(var(--surface-container-high))",
                        border: "1px solid hsl(var(--border))",
                      }}
                    >
                      {item}
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Deployment row */}
            <div className="mt-8 pt-8" style={{ borderTop: "1px solid hsl(var(--border))" }}>
              <div className="flex flex-wrap items-center justify-center gap-4">
                <div
                  className="flex items-center gap-2 px-5 py-2.5 rounded-full text-sm font-medium"
                  style={{
                    backgroundColor: "hsl(var(--primary) / 0.1)",
                    color: "hsl(var(--primary))",
                    border: "1px solid hsl(var(--primary) / 0.2)",
                  }}
                >
                  <Cloud className="w-4 h-4" />
                  Vercel — Frontend Edge
                </div>
                <div
                  className="flex items-center gap-2 px-5 py-2.5 rounded-full text-sm font-medium"
                  style={{
                    backgroundColor: "hsl(var(--accent) / 0.1)",
                    color: "hsl(var(--accent))",
                    border: "1px solid hsl(var(--accent) / 0.2)",
                  }}
                >
                  <Server className="w-4 h-4" />
                  Cloud Run — Backend Containers
                </div>
              </div>
            </div>
          </div>
        </motion.section>

        {/* Tech Stack Grid */}
        <motion.section
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.4 }}
          className="mb-24"
        >
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold mb-3 font-[family-name:var(--font-display)]">
              Tech Stack
            </h2>
            <p style={{ color: "hsl(var(--muted-foreground))" }}>
              Modern, production-grade technologies chosen for performance and scalability
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {TECH_STACK.map((section) => (
              <motion.div
                key={section.category}
                whileHover={{ y: -4 }}
                className={`p-6 rounded-2xl border ${isLiquidGlass ? "liquid-glass" : "card-elevated"}`}
                style={{ borderColor: "hsl(var(--border))" }}
              >
                <div className="flex items-center gap-3 mb-5">
                  <div
                    className="w-10 h-10 rounded-xl flex items-center justify-center"
                    style={{ backgroundColor: "hsl(var(--primary) / 0.1)" }}
                  >
                    <section.icon className="w-5 h-5" style={{ color: "hsl(var(--primary))" }} />
                  </div>
                  <h3 className="font-semibold text-lg font-[family-name:var(--font-display)]">
                    {section.category}
                  </h3>
                </div>
                <div className="space-y-3">
                  {section.items.map((item) => (
                    <div key={item.name} className="flex items-start gap-3">
                      <CheckCircle className="w-4 h-4 mt-0.5 flex-shrink-0" style={{ color: "hsl(var(--india-green))" }} />
                      <div>
                        <p className="font-medium text-sm">{item.name}</p>
                        <p className="text-xs" style={{ color: "hsl(var(--muted-foreground))" }}>
                          {item.desc}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </motion.div>
            ))}
          </div>
        </motion.section>

        {/* Performance Targets */}
        <motion.section
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.5 }}
          className="mb-24"
        >
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold mb-3 font-[family-name:var(--font-display)]">
              Performance Targets
            </h2>
            <p style={{ color: "hsl(var(--muted-foreground))" }}>
              Built to be fast, affordable, and reliable at scale
            </p>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {[
              { icon: Timer, label: "Latency", value: "< 60s", desc: "Per document" },
              { icon: IndianRupee, label: "Cost", value: "< ₹8", desc: "Per analysis" },
              { icon: Globe, label: "Languages", value: "5", desc: "EN, HI, TA, TE, BN" },
              { icon: Lock, label: "Security", value: "Signed", desc: "7-day expiry URLs" },
            ].map((stat) => (
              <motion.div
                key={stat.label}
                whileHover={{ scale: 1.03 }}
                className={`p-6 rounded-2xl border text-center ${isLiquidGlass ? "liquid-glass" : "card-elevated"}`}
                style={{ borderColor: "hsl(var(--border))" }}
              >
                <stat.icon className="w-6 h-6 mx-auto mb-3" style={{ color: "hsl(var(--primary))" }} />
                <p className="text-2xl font-bold font-[family-name:var(--font-display)]">{stat.value}</p>
                <p className="text-sm font-medium mt-1">{stat.label}</p>
                <p className="text-xs mt-1" style={{ color: "hsl(var(--muted-foreground))" }}>
                  {stat.desc}
                </p>
              </motion.div>
            ))}
          </div>
        </motion.section>

        {/* GrowthX / AI Weekender */}
        <motion.section
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.6 }}
          className="mb-16"
        >
          <div
            className={`rounded-3xl border p-8 md:p-12 text-center ${isLiquidGlass ? "liquid-glass" : "card-elevated"}`}
            style={{
              borderColor: "hsl(var(--border))",
              background: mode === "dark"
                ? "linear-gradient(135deg, hsl(var(--surface-container)) 0%, hsl(var(--surface-container-high)) 100%)"
                : "linear-gradient(135deg, hsl(var(--surface-container)) 0%, hsl(var(--surface-container-high)) 100%)",
            }}
          >
            <Sparkles className="w-10 h-10 mx-auto mb-4" style={{ color: "hsl(var(--primary))" }} />
            <h2 className="text-2xl md:text-3xl font-bold mb-4 font-[family-name:var(--font-display)]">
              AI Weekender by GrowthX
            </h2>
            <p className="max-w-2xl mx-auto mb-6" style={{ color: "hsl(var(--muted-foreground))" }}>
              This project was built during the <strong>AI Weekender</strong> program by{" "}
              <strong>GrowthX</strong> — a high-intensity builder sprint focused on shipping
              production-ready AI products in a single weekend. The challenge: create an
              autonomous multi-agent system that solves real legal problems for Indian businesses.
            </p>
            <div className="flex flex-wrap items-center justify-center gap-3">
              <span
                className="px-4 py-2 rounded-full text-sm font-medium"
                style={{
                  backgroundColor: "hsl(var(--primary) / 0.1)",
                  color: "hsl(var(--primary))",
                  border: "1px solid hsl(var(--primary) / 0.2)",
                }}
              >
                LangGraph Orchestration
              </span>
              <span
                className="px-4 py-2 rounded-full text-sm font-medium"
                style={{
                  backgroundColor: "hsl(var(--accent) / 0.1)",
                  color: "hsl(var(--accent))",
                  border: "1px solid hsl(var(--accent) / 0.2)",
                }}
              >
                Sarvam 105B
              </span>
              <span
                className="px-4 py-2 rounded-full text-sm font-medium"
                style={{
                  backgroundColor: "hsl(var(--india-green) / 0.1)",
                  color: "hsl(var(--india-green))",
                  border: "1px solid hsl(var(--india-green) / 0.2)",
                }}
              >
                Indian Law Tuned
              </span>
              <span
                className="px-4 py-2 rounded-full text-sm font-medium"
                style={{
                  backgroundColor: "hsl(var(--india-saffron) / 0.1)",
                  color: "hsl(var(--india-saffron))",
                  border: "1px solid hsl(var(--india-saffron) / 0.2)",
                }}
              >
                5 Languages
              </span>
            </div>
          </div>
        </motion.section>

        {/* Footer CTA */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.7, delay: 0.7 }}
          className="text-center"
        >
          <Link
            href={`/${locale}/dashboard`}
            className="btn-primary inline-flex items-center gap-2 px-8 py-4 text-base"
          >
            Try It Now
            <ArrowLeft className="w-5 h-5 rotate-180" />
          </Link>
          <p className="text-sm mt-4" style={{ color: "hsl(var(--muted-foreground))" }}>
            Built with care by Gowtham Ram · Note Mate
          </p>
        </motion.div>
      </div>
    </div>
  );
}
