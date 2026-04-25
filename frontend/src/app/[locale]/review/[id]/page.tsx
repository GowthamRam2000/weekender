"use client";

import { motion, AnimatePresence } from "framer-motion";
import {
  Shield,
  ArrowLeft,
  Download,
  AlertTriangle,
  CheckCircle,
  XCircle,
  MessageSquare,
  FileText,
  Scale,
  ChevronRight,
  Phone,
} from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { getDocumentStatus } from "@/lib/api";
import { useAuth } from "@/components/AuthProvider";
import { useTheme } from "@/components/ThemeProvider";
import { ThemeToggle } from "@/components/ThemeToggle";

interface Redline {
  clause_id: string;
  original: string;
  proposed: string;
  rationale: string;
  risk_rating: string;
  agents_involved: string[];
}

interface Disagreement {
  clause_id: string;
  opinions: {
    agent_id: string;
    risk_rating: string;
    rationale: string;
    confidence: number;
  }[];
}

interface AgentOutput {
  agent_id: string;
  agent_name: string;
  overall_assessment: string;
  findings: Redline[];
  confidence: number;
}

interface DocumentData {
  doc_id: string;
  file_name: string;
  status: string;
  doc_type?: string;
  jurisdiction?: string;
  redlines?: Redline[];
  disagreements?: Disagreement[];
  risk_summary?: {
    critical_count: number;
    high_count: number;
    medium_count: number;
    low_count: number;
    overall_assessment: string;
  };
  redline_pdf_url?: string;
  agent_outputs?: Record<string, AgentOutput>;
}

const riskConfig: Record<string, { color: string; bg: string; border: string; icon: typeof AlertTriangle }> = {
  critical: { color: "text-red-500", bg: "bg-red-500/10", border: "border-red-500/20", icon: XCircle },
  high: { color: "text-orange-500", bg: "bg-orange-500/10", border: "border-orange-500/20", icon: AlertTriangle },
  medium: { color: "text-amber-500", bg: "bg-amber-500/10", border: "border-amber-500/20", icon: AlertTriangle },
  low: { color: "text-emerald-500", bg: "bg-emerald-500/10", border: "border-emerald-500/20", icon: CheckCircle },
  ok: { color: "text-slate-400", bg: "bg-slate-500/10", border: "border-slate-500/20", icon: CheckCircle },
};

export default function ReviewPage() {
  const params = useParams();
  const docId = params.id as string;
  const locale = (params.locale as string) || "en";
  const { user } = useAuth();
  const { mode, style } = useTheme();
  const [data, setData] = useState<DocumentData | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"redlines" | "agents" | "disagreements">("redlines");

  const isLiquidGlass = style === "liquid-glass";

  useEffect(() => {
    const fetchData = async () => {
      try {
        const userId = user?.uid || "anonymous";
        const doc = await getDocumentStatus(userId, docId);
        setData(doc);
      } catch (e) {
        console.error("Failed to fetch document:", e);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [docId, user]);

  if (loading) {
    return (
      <div
        className="min-h-screen flex items-center justify-center"
        style={{ backgroundColor: "hsl(var(--background))" }}
      >
        <div className="text-center">
          <div
            className="w-12 h-12 border-4 rounded-full animate-spin mx-auto mb-4"
            style={{ borderColor: "hsl(var(--primary) / 0.2)", borderTopColor: "hsl(var(--primary))" }}
          />
          <p style={{ color: "hsl(var(--muted-foreground))" }}>Loading analysis...</p>
        </div>
      </div>
    );
  }

  if (!data) {
    return (
      <div
        className="min-h-screen flex items-center justify-center"
        style={{ backgroundColor: "hsl(var(--background))" }}
      >
        <div className="text-center">
          <p style={{ color: "hsl(var(--muted-foreground))" }}>Document not found</p>
          <Link
            href={`/${locale}/dashboard`}
            className="mt-2 inline-block font-medium hover:underline"
            style={{ color: "hsl(var(--primary))" }}
          >
            Back to Dashboard
          </Link>
        </div>
      </div>
    );
  }

  const redlines = data.redlines || [];
  const disagreements = data.disagreements || [];
  const agentOutputs = data.agent_outputs || {};
  const summary = data.risk_summary;

  return (
    <div
      className="min-h-screen transition-colors duration-500"
      style={{
        backgroundColor: "hsl(var(--background))",
        color: "hsl(var(--foreground))",
      }}
    >
      {/* Nav */}
      <nav
        className={`sticky top-0 z-50 border-b ${isLiquidGlass ? 'liquid-glass' : mode === 'dark' ? 'glass-dark' : 'glass'}`}
        style={{ borderColor: "hsl(var(--border))" }}
      >
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link
              href={`/${locale}/dashboard`}
              className="p-2.5 rounded-xl transition-colors hover:opacity-80"
              style={{ backgroundColor: "hsl(var(--muted))" }}
            >
              <ArrowLeft className="w-5 h-5" style={{ color: "hsl(var(--foreground))" }} />
            </Link>
            <div>
              <h1 className="font-semibold font-[family-name:var(--font-display)]">{data.file_name}</h1>
              <p className="text-xs" style={{ color: "hsl(var(--muted-foreground))" }}>
                {data.doc_type?.toUpperCase().replace(/_/g, " ")} • {data.jurisdiction?.toUpperCase() || "INDIA"}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <Link
              href={`/${locale}/about`}
              className="text-sm font-medium transition-opacity hover:opacity-70 hidden sm:block"
              style={{ color: "hsl(var(--muted-foreground))" }}
            >
              About
            </Link>
            <ThemeToggle />
            <Link
              href={`/${locale}/call?doc=${encodeURIComponent(docId)}`}
              className="hidden sm:flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold transition-all hover:scale-105"
              style={{
                backgroundColor: "hsl(var(--primary) / 0.12)",
                color: "hsl(var(--primary))",
              }}
            >
              <Phone className="w-4 h-4" />
              Talk
            </Link>
            {data.redline_pdf_url && (
              <a
                href={data.redline_pdf_url}
                target="_blank"
                rel="noopener noreferrer"
                className="btn-primary flex items-center gap-2 px-4 py-2 text-sm"
              >
                <Download className="w-4 h-4" />
                Download PDF
              </a>
            )}
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Risk Summary Cards */}
        {summary && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8"
          >
            {[
              { label: "Critical", count: summary.critical_count, color: "text-red-500", bg: "bg-red-500/10", border: "border-red-500/15" },
              { label: "High", count: summary.high_count, color: "text-orange-500", bg: "bg-orange-500/10", border: "border-orange-500/15" },
              { label: "Medium", count: summary.medium_count, color: "text-amber-500", bg: "bg-amber-500/10", border: "border-amber-500/15" },
              { label: "Low", count: summary.low_count, color: "text-emerald-500", bg: "bg-emerald-500/10", border: "border-emerald-500/15" },
            ].map((item) => (
              <div
                key={item.label}
                className={`rounded-2xl p-5 border ${item.border} ${item.bg} transition-transform hover:scale-[1.02]`}
              >
                <p className={`text-3xl font-bold ${item.color} font-[family-name:var(--font-display)]`}>{item.count}</p>
                <p className="text-sm mt-1" style={{ color: "hsl(var(--muted-foreground))" }}>{item.label}</p>
              </div>
            ))}
          </motion.div>
        )}

        {/* Tabs */}
        <div className="flex gap-2 mb-6 border-b pb-1" style={{ borderColor: "hsl(var(--border))" }}>
          {[
            { id: "redlines" as const, label: "Redlines", count: redlines.length, icon: FileText },
            { id: "agents" as const, label: "Agent Analysis", count: Object.keys(agentOutputs).length, icon: Shield },
            { id: "disagreements" as const, label: "Disagreements", count: disagreements.length, icon: Scale },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`
                flex items-center gap-2 px-5 py-3 rounded-t-xl text-sm font-medium transition-all
                ${activeTab === tab.id
                  ? "border-b-2"
                  : "opacity-60 hover:opacity-100"
                }
              `}
              style={{
                borderColor: activeTab === tab.id ? "hsl(var(--primary))" : "transparent",
                color: activeTab === tab.id ? "hsl(var(--foreground))" : "hsl(var(--muted-foreground))",
                backgroundColor: activeTab === tab.id ? "hsl(var(--surface-container))" : "transparent",
              }}
            >
              <tab.icon className="w-4 h-4" />
              {tab.label}
              <span
                className="px-2 py-0.5 rounded-full text-xs font-semibold"
                style={{
                  backgroundColor: activeTab === tab.id ? "hsl(var(--primary) / 0.15)" : "hsl(var(--muted))",
                  color: activeTab === tab.id ? "hsl(var(--primary))" : "hsl(var(--muted-foreground))",
                }}
              >
                {tab.count}
              </span>
            </button>
          ))}
        </div>

        <AnimatePresence mode="wait">
          {/* Redlines Tab */}
          {activeTab === "redlines" && (
            <motion.div
              key="redlines"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.2 }}
              className="space-y-4"
            >
              {redlines.length === 0 ? (
                <div className="text-center py-16">
                  <CheckCircle className="w-12 h-12 mx-auto mb-4" style={{ color: "hsl(var(--india-green) / 0.5)" }} />
                  <p style={{ color: "hsl(var(--muted-foreground))" }}>No redlines found. The contract looks clean!</p>
                </div>
              ) : (
                redlines.map((redline, i) => {
                  const config = riskConfig[redline.risk_rating] || riskConfig.ok;
                  const Icon = config.icon;
                  return (
                    <motion.div
                      key={redline.clause_id}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.05 }}
                      className={`rounded-2xl border ${config.border} ${config.bg} p-6`}
                    >
                      <div className="flex items-start gap-4">
                        <div className={`p-2.5 rounded-xl ${config.bg}`}>
                          <Icon className={`w-5 h-5 ${config.color}`} />
                        </div>
                        <div className="flex-1">
                          <div className="flex items-center gap-3 mb-3">
                            <span className={`text-xs font-bold uppercase tracking-wider ${config.color}`}>
                              {redline.risk_rating}
                            </span>
                            <span className="text-xs" style={{ color: "hsl(var(--muted-foreground) / 0.7)" }}>
                              Clause {redline.clause_id}
                            </span>
                          </div>

                          <div className="grid md:grid-cols-2 gap-4 mb-4">
                            <div
                              className="rounded-xl p-4"
                              style={{ backgroundColor: "hsl(var(--background) / 0.6)" }}
                            >
                              <p className="text-xs mb-1.5 font-medium" style={{ color: "hsl(var(--muted-foreground))" }}>Original</p>
                              <p className="text-sm line-through decoration-red-500/40" style={{ color: "hsl(var(--foreground) / 0.8)" }}>
                                {redline.original}
                              </p>
                            </div>
                            <div
                              className="rounded-xl p-4 border"
                              style={{
                                backgroundColor: "hsl(var(--india-green) / 0.08)",
                                borderColor: "hsl(var(--india-green) / 0.15)",
                              }}
                            >
                              <p className="text-xs mb-1.5 font-medium" style={{ color: "hsl(var(--india-green))" }}>Proposed</p>
                              <p className="text-sm" style={{ color: "hsl(var(--foreground))" }}>{redline.proposed}</p>
                            </div>
                          </div>

                          <div className="flex items-start gap-2">
                            <MessageSquare className="w-4 h-4 mt-0.5 flex-shrink-0" style={{ color: "hsl(var(--muted-foreground))" }} />
                            <p className="text-sm" style={{ color: "hsl(var(--muted-foreground))" }}>{redline.rationale}</p>
                          </div>

                          {redline.agents_involved.length > 0 && (
                            <div className="flex items-center gap-2 mt-4 flex-wrap">
                              <span className="text-xs" style={{ color: "hsl(var(--muted-foreground) / 0.7)" }}>Flagged by:</span>
                              {redline.agents_involved.map((agent) => (
                                <span
                                  key={agent}
                                  className="px-2.5 py-1 rounded-full text-xs font-medium"
                                  style={{
                                    backgroundColor: "hsl(var(--primary) / 0.1)",
                                    color: "hsl(var(--primary))",
                                  }}
                                >
                                  {agent}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>
                      </div>
                    </motion.div>
                  );
                })
              )}
            </motion.div>
          )}

          {/* Agents Tab */}
          {activeTab === "agents" && (
            <motion.div
              key="agents"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.2 }}
              className="space-y-4"
            >
              {Object.entries(agentOutputs).map(([key, output], i) => (
                <motion.div
                  key={key}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: i * 0.05 }}
                  className={`rounded-2xl border p-6 ${isLiquidGlass ? 'liquid-glass' : ''}`}
                  style={{
                    backgroundColor: isLiquidGlass ? undefined : "hsl(var(--card))",
                    borderColor: "hsl(var(--border))",
                  }}
                >
                  <div className="flex items-center justify-between mb-4 flex-wrap gap-3">
                    <div className="flex items-center gap-3">
                      <div
                        className="p-2.5 rounded-xl"
                        style={{ backgroundColor: "hsl(var(--primary) / 0.1)" }}
                      >
                        <Shield className="w-5 h-5" style={{ color: "hsl(var(--primary))" }} />
                      </div>
                      <h3 className="font-semibold text-lg font-[family-name:var(--font-display)]">{output.agent_name}</h3>
                    </div>
                    <div className="flex items-center gap-3">
                      <span className="text-xs" style={{ color: "hsl(var(--muted-foreground))" }}>Confidence</span>
                      <div className="w-28 h-2 rounded-full overflow-hidden" style={{ backgroundColor: "hsl(var(--muted))" }}>
                        <motion.div
                          initial={{ width: 0 }}
                          animate={{ width: `${(output.confidence || 0) * 100}%` }}
                          transition={{ duration: 0.8, delay: i * 0.1 }}
                          className="h-full rounded-full"
                          style={{ backgroundColor: "hsl(var(--primary))" }}
                        />
                      </div>
                      <span className="text-xs font-semibold">{Math.round((output.confidence || 0) * 100)}%</span>
                    </div>
                  </div>
                  <p className="text-sm mb-4" style={{ color: "hsl(var(--muted-foreground))" }}>{output.overall_assessment}</p>
                  <div className="text-xs font-medium" style={{ color: "hsl(var(--muted-foreground) / 0.7)" }}>
                    {output.findings?.length || 0} findings
                  </div>
                </motion.div>
              ))}
            </motion.div>
          )}

          {/* Disagreements Tab */}
          {activeTab === "disagreements" && (
            <motion.div
              key="disagreements"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.2 }}
              className="space-y-4"
            >
              {disagreements.length === 0 ? (
                <div className="text-center py-16">
                  <CheckCircle className="w-12 h-12 mx-auto mb-4" style={{ color: "hsl(var(--india-green) / 0.5)" }} />
                  <p style={{ color: "hsl(var(--muted-foreground))" }}>No disagreements found. All agents agree!</p>
                </div>
              ) : (
                disagreements.map((disagreement, i) => (
                  <motion.div
                    key={disagreement.clause_id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: i * 0.05 }}
                    className="rounded-2xl border p-6"
                    style={{
                      backgroundColor: "hsl(var(--card))",
                      borderColor: "hsl(var(--accent) / 0.2)",
                    }}
                  >
                    <div className="flex items-center gap-2 mb-4">
                      <div
                        className="p-2 rounded-xl"
                        style={{ backgroundColor: "hsl(var(--accent) / 0.1)" }}
                      >
                        <Scale className="w-5 h-5" style={{ color: "hsl(var(--accent))" }} />
                      </div>
                      <h3 className="font-semibold font-[family-name:var(--font-display)]">
                        Disagreement on Clause {disagreement.clause_id}
                      </h3>
                    </div>

                    <div className="grid md:grid-cols-2 gap-4">
                      {disagreement.opinions.map((opinion, j) => {
                        const config = riskConfig[opinion.risk_rating] || riskConfig.ok;
                        return (
                          <div
                            key={j}
                            className={`p-5 rounded-xl border ${config.border} ${config.bg}`}
                          >
                            <div className="flex items-center gap-2 mb-3">
                              <span className={`text-xs font-bold uppercase ${config.color}`}>
                                {opinion.risk_rating}
                              </span>
                              <span className="text-xs" style={{ color: "hsl(var(--muted-foreground) / 0.7)" }}>
                                Confidence: {Math.round(opinion.confidence * 100)}%
                              </span>
                            </div>
                            <p className="text-sm" style={{ color: "hsl(var(--foreground) / 0.9)" }}>{opinion.rationale}</p>
                          </div>
                        );
                      })}
                    </div>
                  </motion.div>
                ))
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
