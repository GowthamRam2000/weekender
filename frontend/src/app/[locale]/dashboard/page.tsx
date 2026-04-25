"use client";

import { motion, AnimatePresence } from "framer-motion";
import {
  Shield,
  Upload,
  FileText,
  Clock,
  CheckCircle,
  AlertCircle,
  Download,
  ChevronRight,
  LogOut,
  User,
  Loader2,
  FileType,
  Globe,
  Phone,
} from "lucide-react";
import Link from "next/link";
import { useState, useCallback, useEffect, useRef } from "react";
import { useParams } from "next/navigation";
import { useAuth } from "@/components/AuthProvider";
import { useTheme } from "@/components/ThemeProvider";
import { ThemeToggle } from "@/components/ThemeToggle";
import { uploadDocument, getDocumentStatus, listDocuments } from "@/lib/api";

interface DocumentItem {
  doc_id: string;
  file_name: string;
  status: string;
  uploaded_at: string;
  doc_type?: string;
  redline_pdf_url?: string;
  risk_summary?: {
    critical_count: number;
    high_count: number;
    medium_count: number;
    low_count: number;
  };
}

const INDIAN_DOC_TYPES = [
  { value: "auto", label: "Auto-detect" },
  { value: "employment", label: "Employment Contract" },
  { value: "rent_agreement", label: "Rent / Lease Agreement" },
  { value: "vendor", label: "Vendor / Service Agreement" },
  { value: "nda", label: "NDA / Confidentiality" },
  { value: "mnda", label: "Mutual NDA" },
  { value: "sale_deed", label: "Sale Deed" },
  { value: "power_of_attorney", label: "Power of Attorney" },
  { value: "partnership", label: "Partnership Deed" },
  { value: "mou", label: "MOU / LOI" },
  { value: "saas", label: "SaaS / Software Agreement" },
  { value: "ip_assignment", label: "IP Assignment" },
  { value: "franchise", label: "Franchise Agreement" },
  { value: "loan", label: "Loan / Financing Agreement" },
  { value: "construction", label: "Construction Contract" },
];

export default function DashboardPage() {
  const params = useParams();
  const locale = (params.locale as string) || "en";
  const { user, logout } = useAuth();
  const { mode, style } = useTheme();
  const [isDragging, setIsDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [language, setLanguage] = useState("en");
  const [docType, setDocType] = useState("auto");

  const isLiquidGlass = style === "liquid-glass";

  const handleUploadRef = useRef(async (_file: File) => {});

  const activeIntervalsRef = useRef<Set<ReturnType<typeof setInterval>>>(new Set());
  const pollingDocsRef = useRef<Set<string>>(new Set());

  useEffect(() => {
    if (!user) {
      setDocuments([]);
      return;
    }

    let cancelled = false;
    const loadDocuments = async () => {
      try {
        const result = await listDocuments(user.uid);
        if (!cancelled) {
          setDocuments(result.documents as DocumentItem[]);
        }
      } catch (error) {
        console.error("Failed to load documents:", error);
      }
    };

    void loadDocuments();
    return () => {
      cancelled = true;
    };
  }, [user]);

  const pollStatus = async (docId: string, userId: string) => {
    if (pollingDocsRef.current.has(docId)) return;
    pollingDocsRef.current.add(docId);

    const interval = setInterval(async () => {
      try {
        const status = await getDocumentStatus(userId, docId);
        setDocuments((prev) =>
          prev.map((doc) =>
            doc.doc_id === docId
              ? {
                  ...doc,
                  status: status.status,
                  doc_type: status.doc_type || doc.doc_type,
                  redline_pdf_url: status.redline_pdf_url,
                  risk_summary: status.risk_summary,
                }
              : doc
          )
        );
        if (status.status === "completed" || status.status === "failed") {
          clearInterval(interval);
          activeIntervalsRef.current.delete(interval);
          pollingDocsRef.current.delete(docId);
        }
      } catch (e) {
        clearInterval(interval);
        activeIntervalsRef.current.delete(interval);
        pollingDocsRef.current.delete(docId);
      }
    }, 5000);
    activeIntervalsRef.current.add(interval);
  };

  useEffect(() => {
    if (!user) return;
    documents
      .filter((doc) => ["analyzing", "parsing", "redlining", "queued"].includes(doc.status))
      .forEach((doc) => {
        void pollStatus(doc.doc_id, user.uid);
      });
  }, [documents, user]);

  // Clean up all polling intervals on unmount
  useEffect(() => {
    const intervals = activeIntervalsRef.current;
    return () => {
      intervals.forEach((interval) => clearInterval(interval));
      intervals.clear();
      pollingDocsRef.current.clear();
    };
  }, []);

  const handleUpload = async (file: File) => {
    setUploading(true);
    try {
      const userId = user?.uid || "anonymous";
      const result = await uploadDocument(file, userId, language, docType);
      setDocuments((prev) => [
        {
          doc_id: result.doc_id,
          file_name: file.name,
          status: "analyzing",
          doc_type: docType === "auto" ? undefined : docType,
          uploaded_at: new Date().toISOString(),
        },
        ...prev,
      ]);
      pollStatus(result.doc_id, userId);
    } catch (error) {
      console.error("Upload failed:", error);
      alert("Upload failed. Please try again.");
    } finally {
      setUploading(false);
    }
  };

  useEffect(() => {
    handleUploadRef.current = handleUpload;
  });

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback(
    async (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);
      const files = e.dataTransfer.files;
      if (files.length > 0) {
        await handleUploadRef.current(files[0]);
      }
    },
    []
  );

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      await handleUploadRef.current(file);
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "completed":
        return <CheckCircle className="w-5 h-5" style={{ color: "hsl(var(--india-green))" }} />;
      case "analyzing":
      case "parsing":
      case "redlining":
        return <Loader2 className="w-5 h-5 animate-spin" style={{ color: "hsl(var(--primary))" }} />;
      case "failed":
        return <AlertCircle className="w-5 h-5" style={{ color: "hsl(var(--destructive))" }} />;
      default:
        return <Clock className="w-5 h-5" style={{ color: "hsl(var(--muted-foreground))" }} />;
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case "completed":
        return "Completed";
      case "analyzing":
        return "Analyzing...";
      case "parsing":
        return "Parsing...";
      case "redlining":
        return "Generating PDF...";
      case "failed":
        return "Failed";
      default:
        return "Queued";
    }
  };

  const getDocTypeLabel = (type?: string) => {
    if (!type) return null;
    const found = INDIAN_DOC_TYPES.find((d) => d.value === type);
    return found?.label || type;
  };

  const latestCallableDoc = documents.find((doc) => doc.status === "completed") || documents[0];
  const callHref = latestCallableDoc
    ? `/${locale}/call?doc=${encodeURIComponent(latestCallableDoc.doc_id)}`
    : `/${locale}/call`;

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
        className={`sticky top-0 z-50 border-b ${isLiquidGlass ? 'liquid-glass' : mode === 'dark' ? 'glass-dark' : 'glass'}`}
        style={{ borderColor: "hsl(var(--border))" }}
      >
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2">
            <Shield className="w-7 h-7" style={{ color: "hsl(var(--primary))" }} />
            <span className="text-lg font-bold font-[family-name:var(--font-display)]">40AI Legal</span>
          </Link>
          <div className="flex items-center gap-4">
            <Link
              href={`/${locale}/about`}
              className="text-sm font-medium transition-opacity hover:opacity-70 hidden sm:block"
              style={{ color: "hsl(var(--muted-foreground))" }}
            >
              About
            </Link>
            <Link
              href={callHref}
              className="hidden sm:flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold transition-all hover:scale-105"
              style={{
                backgroundColor: "hsl(var(--primary) / 0.12)",
                color: "hsl(var(--primary))",
              }}
            >
              <Phone className="w-4 h-4" />
              Talk to AI Lawyer
            </Link>
            <ThemeToggle />
            {user && (
              <div className="flex items-center gap-3">
                <div className="flex items-center gap-2 text-sm" style={{ color: "hsl(var(--muted-foreground))" }}>
                  <User className="w-4 h-4" />
                  <span className="hidden sm:inline">{user.displayName || user.email}</span>
                </div>
                <button
                  onClick={logout}
                  className="p-2 rounded-lg transition-colors hover:opacity-80"
                  style={{ backgroundColor: "hsl(var(--muted))" }}
                  title="Logout"
                >
                  <LogOut className="w-4 h-4" style={{ color: "hsl(var(--muted-foreground))" }} />
                </button>
              </div>
            )}
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 py-10">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-10"
        >
          <h1 className="text-3xl font-bold mb-2 font-[family-name:var(--font-display)]">Dashboard</h1>
          <p style={{ color: "hsl(var(--muted-foreground))" }}>
            Upload contracts and review AI-generated analysis
          </p>
        </motion.div>

        {/* Upload Zone */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="mb-10"
        >
          <div
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            className={`
              relative border-2 border-dashed rounded-3xl p-12 text-center transition-all duration-300
              ${isDragging
                ? "scale-[1.02]"
                : "hover:scale-[1.01]"
              }
            `}
            style={{
              borderColor: isDragging ? "hsl(var(--primary))" : "hsl(var(--border))",
              backgroundColor: isDragging ? "hsl(var(--primary) / 0.05)" : "hsl(var(--surface-container))",
            }}
          >
            <input
              type="file"
              accept=".pdf,.docx,.txt,.md"
              onChange={handleFileSelect}
              className="hidden"
              id="file-upload"
            />
            <label htmlFor="file-upload" className="cursor-pointer block">
              {uploading ? (
                <div className="flex flex-col items-center gap-3">
                  <Loader2 className="w-12 h-12 animate-spin" style={{ color: "hsl(var(--primary))" }} />
                  <p className="text-lg font-medium">Uploading...</p>
                </div>
              ) : (
                <>
                  <motion.div
                    animate={{ y: isDragging ? -8 : 0 }}
                    className="inline-flex items-center justify-center w-20 h-20 rounded-3xl mb-5"
                    style={{ backgroundColor: "hsl(var(--primary) / 0.1)" }}
                  >
                    <Upload className="w-10 h-10" style={{ color: "hsl(var(--primary))" }} />
                  </motion.div>
                  <p className="text-lg font-medium mb-2">
                    Drop your contract here, or click to browse
                  </p>
                  <p className="text-sm" style={{ color: "hsl(var(--muted-foreground))" }}>
                    PDF, DOCX, TXT up to 50MB
                  </p>
                </>
              )}
            </label>
          </div>

          {/* Controls */}
          <div className="flex flex-wrap items-center gap-4 mt-6 justify-center">
            <div className="flex items-center gap-3">
              <FileType className="w-4 h-4" style={{ color: "hsl(var(--muted-foreground))" }} />
              <span className="text-sm" style={{ color: "hsl(var(--muted-foreground))" }}>Document type:</span>
              <select
                value={docType}
                onChange={(e) => setDocType(e.target.value)}
                className="rounded-xl px-4 py-2 text-sm font-medium transition-all focus:outline-none focus:ring-2"
                style={{
                  backgroundColor: "hsl(var(--surface-container-high))",
                  color: "hsl(var(--foreground))",
                  borderColor: "hsl(var(--border))",
                  borderWidth: "1px",
                }}
              >
                {INDIAN_DOC_TYPES.map((t) => (
                  <option key={t.value} value={t.value}>{t.label}</option>
                ))}
              </select>
            </div>

            <div className="flex items-center gap-3">
              <Globe className="w-4 h-4" style={{ color: "hsl(var(--muted-foreground))" }} />
              <span className="text-sm" style={{ color: "hsl(var(--muted-foreground))" }}>Output language:</span>
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="rounded-xl px-4 py-2 text-sm font-medium transition-all focus:outline-none focus:ring-2"
                style={{
                  backgroundColor: "hsl(var(--surface-container-high))",
                  color: "hsl(var(--foreground))",
                  borderColor: "hsl(var(--border))",
                  borderWidth: "1px",
                }}
              >
                <option value="en">English</option>
                <option value="hi">Hindi</option>
                <option value="ta">Tamil</option>
                <option value="te">Telugu</option>
                <option value="bn">Bengali</option>
              </select>
            </div>
          </div>
        </motion.div>

        {/* Call to Action */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.15 }}
          className="mb-10"
        >
          <Link
            href={callHref}
            className={`group flex items-center justify-between p-6 rounded-3xl border transition-all duration-300 hover:scale-[1.01] ${
              isLiquidGlass ? 'liquid-glass' : ''
            }`}
            style={{
              backgroundColor: isLiquidGlass ? undefined : "hsl(var(--surface-container))",
              borderColor: "hsl(var(--primary) / 0.2)",
            }}
          >
            <div className="flex items-center gap-4">
              <div
                className="w-14 h-14 rounded-2xl flex items-center justify-center"
                style={{ backgroundColor: "hsl(var(--primary) / 0.1)" }}
              >
                <Phone className="w-7 h-7" style={{ color: "hsl(var(--primary))" }} />
              </div>
              <div>
                <h3 className="text-lg font-semibold font-[family-name:var(--font-display)]">
                  Talk to AI Lawyer
                </h3>
                <p className="text-sm" style={{ color: "hsl(var(--muted-foreground))" }}>
                  Ask questions about your document in Hindi, Tamil, Telugu, Bengali, or English
                </p>
              </div>
            </div>
            <ChevronRight
              className="w-6 h-6 transition-transform group-hover:translate-x-1"
              style={{ color: "hsl(var(--primary))" }}
            />
          </Link>
        </motion.div>

        {/* Documents List */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <h2 className="text-xl font-semibold mb-4 font-[family-name:var(--font-display)]">Recent Documents</h2>

          {documents.length === 0 ? (
            <div
              className="text-center py-16 rounded-3xl border"
              style={{
                backgroundColor: "hsl(var(--surface-container))",
                borderColor: "hsl(var(--border))",
              }}
            >
              <FileText className="w-12 h-12 mx-auto mb-4" style={{ color: "hsl(var(--muted-foreground) / 0.5)" }} />
              <p style={{ color: "hsl(var(--muted-foreground))" }}>No documents yet</p>
              <p className="text-sm mt-1" style={{ color: "hsl(var(--muted-foreground) / 0.7)" }}>
                Upload your first contract to get started
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              <AnimatePresence>
                {documents.map((doc, index) => (
                  <motion.div
                    key={doc.doc_id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: 20 }}
                    transition={{ delay: index * 0.05 }}
                    whileHover={{ scale: 1.005 }}
                    className={`group flex items-center gap-4 p-5 rounded-2xl border transition-all duration-300 ${
                      isLiquidGlass ? 'liquid-glass' : ''
                    }`}
                    style={{
                      backgroundColor: isLiquidGlass ? undefined : "hsl(var(--card))",
                      borderColor: "hsl(var(--border))",
                    }}
                  >
                    <div className="flex-shrink-0">
                      <div
                        className="w-12 h-12 rounded-xl flex items-center justify-center"
                        style={{ backgroundColor: "hsl(var(--primary) / 0.1)" }}
                      >
                        <FileText className="w-6 h-6" style={{ color: "hsl(var(--primary) / 0.6)" }} />
                      </div>
                    </div>

                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        <h3 className="font-medium truncate">{doc.file_name}</h3>
                        {doc.doc_type && (
                          <span
                            className="hidden sm:inline-flex px-2 py-0.5 rounded-full text-xs font-medium"
                            style={{
                              backgroundColor: "hsl(var(--accent) / 0.12)",
                              color: "hsl(var(--accent))",
                            }}
                          >
                            {getDocTypeLabel(doc.doc_type)}
                          </span>
                        )}
                      </div>
                      <div className="flex items-center gap-3 mt-1.5 flex-wrap">
                        <span className="flex items-center gap-1.5 text-sm" style={{ color: "hsl(var(--muted-foreground))" }}>
                          {getStatusIcon(doc.status)}
                          {getStatusText(doc.status)}
                        </span>
                        <span className="text-xs" style={{ color: "hsl(var(--muted-foreground) / 0.7)" }}>
                          {doc.uploaded_at ? new Date(doc.uploaded_at).toLocaleDateString() : "Just now"}
                        </span>
                        {doc.risk_summary && (
                          <div className="flex items-center gap-2">
                            {doc.risk_summary.critical_count > 0 && (
                              <span className="risk-critical px-2 py-0.5 text-xs rounded-full font-medium">
                                {doc.risk_summary.critical_count} Critical
                              </span>
                            )}
                            {doc.risk_summary.high_count > 0 && (
                              <span className="risk-high px-2 py-0.5 text-xs rounded-full font-medium">
                                {doc.risk_summary.high_count} High
                              </span>
                            )}
                            {doc.risk_summary.medium_count > 0 && (
                              <span className="risk-medium px-2 py-0.5 text-xs rounded-full font-medium">
                                {doc.risk_summary.medium_count} Medium
                              </span>
                            )}
                            {doc.risk_summary.low_count > 0 && (
                              <span className="risk-low px-2 py-0.5 text-xs rounded-full font-medium">
                                {doc.risk_summary.low_count} Low
                              </span>
                            )}
                          </div>
                        )}
                      </div>
                    </div>

                    <div className="flex items-center gap-2">
                      {doc.status === "completed" && (
                        <>
                          {doc.redline_pdf_url && (
                            <motion.a
                              whileHover={{ scale: 1.1 }}
                              whileTap={{ scale: 0.9 }}
                              href={doc.redline_pdf_url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="p-2.5 rounded-xl transition-colors"
                              style={{ backgroundColor: "hsl(var(--muted))" }}
                              title="Download PDF"
                            >
                              <Download className="w-5 h-5" style={{ color: "hsl(var(--muted-foreground))" }} />
                            </motion.a>
                          )}
                          <Link
                            href={`/${locale}/review/${doc.doc_id}`}
                            className="group flex items-center gap-1 px-5 py-2.5 rounded-xl text-sm font-semibold transition-all hover:translate-x-0.5"
                            style={{
                              backgroundColor: "hsl(var(--primary) / 0.12)",
                              color: "hsl(var(--primary))",
                            }}
                          >
                            Review
                            <ChevronRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
                          </Link>
                        </>
                      )}
                    </div>
                  </motion.div>
                ))}
              </AnimatePresence>
            </div>
          )}
        </motion.div>
      </div>
    </div>
  );
}
