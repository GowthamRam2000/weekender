"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useParams, useRouter } from "next/navigation";
import {
  Mic,
  PhoneOff,
  Volume2,
  Loader2,
  FileText,
  ArrowLeft,
  Phone,
} from "lucide-react";
import Link from "next/link";
import { useAuth } from "@/components/AuthProvider";
import { useTheme } from "@/components/ThemeProvider";
import { createCallSession, sendCallTurn, endCallSession } from "@/lib/api";

interface Turn {
  id: string;
  role: "user" | "assistant";
  text: string;
  audioUrl?: string;
}

type CallPhase =
  | "initializing"
  | "ringing"
  | "connected"
  | "recording"
  | "thinking"
  | "speaking"
  | "idle"
  | "error";

export default function CallPage() {
  const params = useParams();
  const router = useRouter();
  const locale = (params.locale as string) || "en";
  const { user } = useAuth();
  const { style } = useTheme();

  const [sessionId, setSessionId] = useState<string | null>(null);
  const [phase, setPhase] = useState<CallPhase>("initializing");
  const [turns, setTurns] = useState<Turn[]>([]);
  const [error, setError] = useState("");
  const [detectedLanguage, setDetectedLanguage] = useState<string | null>(null);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const audioPlayerRef = useRef<HTMLAudioElement | null>(null);
  const transcriptEndRef = useRef<HTMLDivElement | null>(null);
  const statusRegionRef = useRef<HTMLDivElement | null>(null);

  // Web Audio refs for silence detection
  const audioContextRef = useRef<AudioContext | null>(null);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const silenceTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const silenceCheckIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const maxRecordingTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const noSpeechTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const recordingStartedAtRef = useRef(0);
  const recordingMimeTypeRef = useRef("audio/webm");
  const speechHeardRef = useRef(false);
  const ambientNoiseFloorRef = useRef<number | null>(null);
  const speechFrameCountRef = useRef(0);

  // Prevent double-initialization (React Strict Mode)
  const hasInitiatedRef = useRef(false);
  // Track timeouts so we can clear them
  const welcomeTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const followUpTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const isLiquidGlass = style === "liquid-glass";

  // Stop any currently playing audio before starting new
  const stopCurrentAudio = useCallback(() => {
    if (audioPlayerRef.current) {
      audioPlayerRef.current.pause();
      audioPlayerRef.current.currentTime = 0;
      audioPlayerRef.current.src = "";
      audioPlayerRef.current = null;
    }
  }, []);

  // Auto-scroll transcript
  useEffect(() => {
    transcriptEndRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [turns, phase]);

  // Announce status changes to screen readers
  useEffect(() => {
    if (statusRegionRef.current) {
      statusRegionRef.current.textContent =
        phase === "initializing"
          ? "Connecting to AI Lawyer"
          : phase === "ringing"
          ? "Ringing"
          : phase === "connected"
          ? "Connected"
          : phase === "recording"
          ? "Listening"
          : phase === "thinking"
          ? "AI Lawyer is thinking"
          : phase === "speaking"
          ? "AI Lawyer is speaking"
          : phase === "error"
          ? "An error occurred"
          : "Tap mic to speak";
    }
  }, [phase]);

  // Play ringtone using Web Audio API
  const playRingtone = useCallback(() => {
    try {
      const ctx = new (window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext)();
      const duration = 5; // 5 seconds
      const startTime = ctx.currentTime;

      // Create two oscillators for classic phone ring (440Hz + 480Hz)
      const osc1 = ctx.createOscillator();
      const osc2 = ctx.createOscillator();
      const gain = ctx.createGain();

      osc1.type = "sine";
      osc1.frequency.value = 440;
      osc2.type = "sine";
      osc2.frequency.value = 480;

      osc1.connect(gain);
      osc2.connect(gain);
      gain.connect(ctx.destination);

      // Ring pattern: 2s on, 4s off — for 5s total we get one burst
      gain.gain.setValueAtTime(0.15, startTime);
      gain.gain.exponentialRampToValueAtTime(0.001, startTime + 2);
      gain.gain.setValueAtTime(0, startTime + 2.1);

      osc1.start(startTime);
      osc2.start(startTime);
      osc1.stop(startTime + duration);
      osc2.stop(startTime + duration);

      // Clean up
      setTimeout(() => {
        ctx.close();
      }, duration * 1000 + 100);
    } catch {
      // Ignore audio errors
    }
  }, []);

  // Initialize session and start flow
  const initializeCall = useCallback(async () => {
    if (hasInitiatedRef.current) return;
    hasInitiatedRef.current = true;

    if (!user) {
      setPhase("error");
      setError("Please sign in to use voice calls.");
      return;
    }

    try {
      const docIdParam =
        typeof window !== "undefined"
          ? new URLSearchParams(window.location.search).get("doc")
          : null;
      const result = await createCallSession(docIdParam || undefined, "en");
      setSessionId(result.session_id);

      // Start ringtone
      setPhase("ringing");
      playRingtone();

      // After ringtone, play welcome and auto-start recording
      welcomeTimeoutRef.current = setTimeout(() => {
        setPhase("connected");
        if (result.welcome_audio_url) {
          stopCurrentAudio();
          const welcomeAudio = new Audio(result.welcome_audio_url);
          audioPlayerRef.current = welcomeAudio;
          welcomeAudio.onended = () => {
            setPhase("idle");
            // Auto-start recording after welcome
            void startRecording();
          };
          welcomeAudio.play().catch(() => {
            setPhase("idle");
            void startRecording();
          });
        } else {
          setPhase("idle");
          void startRecording();
        }
      }, 5000);
    } catch {
      setPhase("error");
      setError("Failed to start call session. Please try again.");
    }
  }, [user, playRingtone, stopCurrentAudio]);

  useEffect(() => {
    if (user && !sessionId && phase === "initializing" && !hasInitiatedRef.current) {
      void initializeCall();
    }
  }, [user, sessionId, phase, initializeCall]);

  // Silence detection using Web Audio API
  const startSilenceDetection = useCallback((stream: MediaStream) => {
    try {
      const ctx = new (window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext)();
      const source = ctx.createMediaStreamSource(stream);
      const analyser = ctx.createAnalyser();
      analyser.fftSize = 1024;
      source.connect(analyser);

      audioContextRef.current = ctx;
      analyserRef.current = analyser;

      const dataArray = new Uint8Array(analyser.fftSize);
      const baselineDurationMs = 700;
      const baselineSamples: number[] = [];
      const silenceDuration = 1200;
      let lastSpeechAt = Date.now();

      const checkSilence = () => {
        if (!analyserRef.current || phaseRef.current !== "recording") return;

        analyserRef.current.getByteTimeDomainData(dataArray);
        const rms = Math.sqrt(
          dataArray.reduce((sum, value) => {
            const normalized = (value - 128) / 128;
            return sum + normalized * normalized;
          }, 0) / dataArray.length
        );

        const elapsedMs = Date.now() - recordingStartedAtRef.current;
        if (elapsedMs < baselineDurationMs) {
          baselineSamples.push(rms);
          return;
        }

        if (ambientNoiseFloorRef.current === null) {
          const baseline =
            baselineSamples.reduce((sum, sample) => sum + sample, 0) /
            Math.max(1, baselineSamples.length);
          ambientNoiseFloorRef.current = baseline;
        }

        const speechThreshold = Math.max(0.025, ambientNoiseFloorRef.current * 3.2);
        if (rms > speechThreshold) {
          speechFrameCountRef.current += 1;
          if (speechFrameCountRef.current < 3) return;

          speechHeardRef.current = true;
          lastSpeechAt = Date.now();
          if (noSpeechTimeoutRef.current) {
            clearTimeout(noSpeechTimeoutRef.current);
            noSpeechTimeoutRef.current = null;
          }
          if (silenceTimeoutRef.current) {
            clearTimeout(silenceTimeoutRef.current);
            silenceTimeoutRef.current = null;
          }
          return;
        }

        speechFrameCountRef.current = Math.max(0, speechFrameCountRef.current - 1);
        if (
          speechHeardRef.current &&
          Date.now() - lastSpeechAt > silenceDuration &&
          !silenceTimeoutRef.current
        ) {
          silenceTimeoutRef.current = setTimeout(() => {
            stopRecording();
          }, 100);
        }
      };

      silenceCheckIntervalRef.current = setInterval(checkSilence, 200);
    } catch {
      // Silence detection not available, user must stop manually
    }
  }, []);

  // Use a ref for phase so silence detection callback always reads latest
  const phaseRef = useRef(phase);
  useEffect(() => {
    phaseRef.current = phase;
  }, [phase]);

  // Keyboard support for mic toggle (Space key)
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.code === "Space" && !e.repeat) {
        // Don't capture if typing in an input
        if (["INPUT", "TEXTAREA", "SELECT"].includes((e.target as HTMLElement).tagName)) {
          return;
        }
        e.preventDefault();
        if (phaseRef.current === "idle") {
          void startRecording();
        } else if (phaseRef.current === "recording") {
          stopRecording();
        }
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => {
      window.removeEventListener("keydown", handleKeyDown);
    };
  }, []);

  // Start recording
  const startRecording = async () => {
    if (!sessionId || phaseRef.current === "recording") return;
    setError("");
    audioChunksRef.current = [];
    speechHeardRef.current = false;
    ambientNoiseFloorRef.current = null;
    speechFrameCountRef.current = 0;

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;
      const supportedMimeType = [
        "audio/webm;codecs=opus",
        "audio/webm",
        "audio/mp4",
      ].find((type) => MediaRecorder.isTypeSupported(type));
      const mediaRecorder = new MediaRecorder(
        stream,
        supportedMimeType ? { mimeType: supportedMimeType } : undefined
      );
      recordingMimeTypeRef.current =
        mediaRecorder.mimeType || supportedMimeType || "audio/webm";
      recordingStartedAtRef.current = Date.now();

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        stream.getTracks().forEach((track) => track.stop());
        streamRef.current = null;
        cleanupSilenceDetection();
        const recordingDurationMs = Date.now() - recordingStartedAtRef.current;
        const audioBlob = new Blob(audioChunksRef.current, {
          type: recordingMimeTypeRef.current,
        });
        if (
          !speechHeardRef.current ||
          recordingDurationMs < 600 ||
          audioBlob.size < 1024
        ) {
          setPhase("idle");
          return;
        }
        await handleTurn(audioBlob);
      };

      mediaRecorderRef.current = mediaRecorder;
      mediaRecorder.start(250);
      setPhase("recording");

      // Start silence detection
      startSilenceDetection(stream);
      noSpeechTimeoutRef.current = setTimeout(() => {
        if (!speechHeardRef.current && phaseRef.current === "recording") {
          stopRecording();
        }
      }, 8000);
      maxRecordingTimeoutRef.current = setTimeout(() => {
        if (phaseRef.current === "recording") {
          stopRecording();
        }
      }, 25000);
    } catch {
      setError("Microphone access denied. Please allow mic permissions.");
      setPhase("idle");
    }
  };

  const stopRecording = () => {
    if (
      mediaRecorderRef.current &&
      mediaRecorderRef.current.state !== "inactive"
    ) {
      mediaRecorderRef.current.stop();
    }
    cleanupSilenceDetection();
  };

  const cleanupSilenceDetection = () => {
    if (silenceTimeoutRef.current) {
      clearTimeout(silenceTimeoutRef.current);
      silenceTimeoutRef.current = null;
    }
    if (silenceCheckIntervalRef.current) {
      clearInterval(silenceCheckIntervalRef.current);
      silenceCheckIntervalRef.current = null;
    }
    if (noSpeechTimeoutRef.current) {
      clearTimeout(noSpeechTimeoutRef.current);
      noSpeechTimeoutRef.current = null;
    }
    if (maxRecordingTimeoutRef.current) {
      clearTimeout(maxRecordingTimeoutRef.current);
      maxRecordingTimeoutRef.current = null;
    }
    if (audioContextRef.current) {
      audioContextRef.current.close().catch(() => {});
      audioContextRef.current = null;
    }
    analyserRef.current = null;
    ambientNoiseFloorRef.current = null;
    speechFrameCountRef.current = 0;
  };

  // Process turn
  const handleTurn = async (audioBlob: Blob) => {
    if (!sessionId) return;

    const userTurnId = `user_${Date.now()}`;
    setTurns((prev) => [
      ...prev,
      { id: userTurnId, role: "user", text: "..." },
    ]);
    setPhase("thinking");

    try {
      const result = await sendCallTurn(sessionId, audioBlob);

      // Update user turn with actual transcribed text
      setTurns((prev) =>
        prev.map((t) =>
          t.id === userTurnId ? { ...t, text: result.user_text || "..." } : t
        )
      );

      // Track detected language
      if (result.detected_language) {
        setDetectedLanguage(result.detected_language);
      }

      const assistantTurn: Turn = {
        id: result.turn_id,
        role: "assistant",
        text: result.text,
        audioUrl: result.audio_url,
      };

      setTurns((prev) => [...prev, assistantTurn]);
      setPhase("speaking");

      // Stop any previous audio before playing new response
      stopCurrentAudio();

      // Auto-play audio (no visible controls)
      if (result.audio_url) {
        const audio = new Audio(result.audio_url);
        audioPlayerRef.current = audio;
        audio.onended = () => {
          setPhase("idle");
          // Auto-start recording for follow-up after a short delay
          followUpTimeoutRef.current = setTimeout(() => {
            if (phaseRef.current === "idle") {
              void startRecording();
            }
          }, 800);
        };
        audio.play().catch(() => {
          setPhase("idle");
          followUpTimeoutRef.current = setTimeout(() => {
            if (phaseRef.current === "idle") {
              void startRecording();
            }
          }, 800);
        });
      } else {
        setPhase("idle");
      }
    } catch {
      setError("Failed to get response. Please try again.");
      setPhase("idle");
      setTurns((prev) => prev.filter((t) => t.id !== userTurnId));
    }
  };

  // End call
  const handleEndCall = async () => {
    if (sessionId) {
      try {
        await endCallSession(sessionId);
      } catch {
        // ignore
      }
    }
    // Clear all pending timeouts
    if (welcomeTimeoutRef.current) {
      clearTimeout(welcomeTimeoutRef.current);
      welcomeTimeoutRef.current = null;
    }
    if (followUpTimeoutRef.current) {
      clearTimeout(followUpTimeoutRef.current);
      followUpTimeoutRef.current = null;
    }
    cleanupSilenceDetection();
    stopCurrentAudio();
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
    }
    router.push(`/${locale}/dashboard`);
  };

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (welcomeTimeoutRef.current) clearTimeout(welcomeTimeoutRef.current);
      if (followUpTimeoutRef.current) clearTimeout(followUpTimeoutRef.current);
      cleanupSilenceDetection();
      stopCurrentAudio();
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((t) => t.stop());
      }
    };
  }, [stopCurrentAudio]);

  const isBusy = phase === "ringing" || phase === "connected" || phase === "thinking" || phase === "speaking";

  return (
    <div
      className="min-h-[100dvh] flex flex-col relative overflow-hidden"
      style={{
        backgroundColor: "hsl(var(--background))",
        color: "hsl(var(--foreground))",
      }}
    >
      {/* Animated background */}
      <div className="absolute inset-0 pointer-events-none" aria-hidden="true">
        <div
          className="absolute top-1/4 left-1/4 w-96 h-96 rounded-full blur-3xl opacity-20"
          style={{ backgroundColor: "hsl(var(--primary))" }}
        />
        <div
          className="absolute bottom-1/4 right-1/4 w-80 h-80 rounded-full blur-3xl opacity-15"
          style={{ backgroundColor: "hsl(var(--accent))" }}
        />
      </div>

      {/* Header */}
      <nav
        className={`relative z-10 flex items-center justify-between px-4 sm:px-6 py-3 sm:py-4 border-b ${
          isLiquidGlass ? "liquid-glass" : ""
        }`}
        style={{ borderColor: "hsl(var(--border))" }}
      >
        <div className="flex items-center gap-2 sm:gap-3">
          <Link
            href={`/${locale}/dashboard`}
            className="p-2 rounded-xl transition-colors hover:opacity-80 focus:outline-none focus:ring-2 focus:ring-primary/50"
            style={{ backgroundColor: "hsl(var(--muted))" }}
            aria-label="Back to dashboard"
          >
            <ArrowLeft
              className="w-5 h-5"
              style={{ color: "hsl(var(--foreground))" }}
            />
          </Link>
          <div className="flex items-center gap-2">
            <div
              className="w-8 h-8 rounded-full flex items-center justify-center"
              style={{ backgroundColor: "hsl(var(--primary) / 0.15)" }}
            >
              <Phone className="w-4 h-4" style={{ color: "hsl(var(--primary))" }} />
            </div>
            <div>
              <h1 className="text-base sm:text-lg font-semibold font-[family-name:var(--font-display)] leading-tight">
                AI Lawyer
              </h1>
              <p
                className="text-[10px] sm:text-xs leading-tight"
                style={{ color: "hsl(var(--muted-foreground))" }}
              >
                {detectedLanguage
                  ? `Speaking in ${detectedLanguage.toUpperCase()}`
                  : "Voice Call"}
              </p>
            </div>
          </div>
        </div>

        <button
          onClick={handleEndCall}
          className="flex items-center gap-1.5 sm:gap-2 px-3 sm:px-4 py-2 rounded-xl text-xs sm:text-sm font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-destructive/50"
          style={{
            backgroundColor: "hsl(var(--destructive) / 0.12)",
            color: "hsl(var(--destructive))",
          }}
          aria-label="End call"
        >
          <PhoneOff className="w-4 h-4" aria-hidden="true" />
          <span className="hidden sm:inline">End</span>
          <span className="sr-only sm:hidden">End call</span>
        </button>
      </nav>

      {/* Main Content */}
      <div className="relative z-10 flex-1 flex flex-col max-w-3xl mx-auto w-full px-4 sm:px-6 py-4 sm:py-6 min-h-0">
        {/* Status — aria-live region for screen readers */}
        <div className="text-center mb-4 sm:mb-6">
          <div
            ref={statusRegionRef}
            aria-live="polite"
            aria-atomic="true"
            className="sr-only"
          />
          <AnimatePresence mode="wait">
            <motion.div
              key={phase}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs sm:text-sm font-medium"
              style={{
                backgroundColor:
                  phase === "recording"
                    ? "hsl(var(--destructive) / 0.12)"
                    : "hsl(var(--muted))",
                color:
                  phase === "recording"
                    ? "hsl(var(--destructive))"
                    : "hsl(var(--muted-foreground))",
              }}
              aria-hidden="true"
            >
              {phase === "ringing" && (
                <>
                  <span
                    className="w-2 h-2 rounded-full animate-pulse flex-shrink-0"
                    style={{ backgroundColor: "hsl(var(--primary))" }}
                  />
                  Ringing...
                </>
              )}
              {phase === "connected" && (
                <>
                  <span
                    className="w-2 h-2 rounded-full flex-shrink-0"
                    style={{ backgroundColor: "#22c55e" }}
                  />
                  Connected
                </>
              )}
              {phase === "idle" && (
                <Volume2 className="w-4 h-4" aria-hidden="true" />
              )}
              {phase === "recording" && (
                <span
                  className="w-2 h-2 rounded-full animate-pulse flex-shrink-0"
                  style={{ backgroundColor: "hsl(var(--destructive))" }}
                />
              )}
              {phase === "thinking" && (
                <Loader2 className="w-4 h-4 animate-spin" aria-hidden="true" />
              )}
              {phase === "speaking" && (
                <Volume2 className="w-4 h-4 animate-pulse" aria-hidden="true" />
              )}
              {phase === "idle" && "Tap mic to speak"}
              {phase === "recording" && "Listening..."}
              {phase === "thinking" && "AI Lawyer is thinking..."}
              {phase === "speaking" && "Speaking..."}
            </motion.div>
          </AnimatePresence>
        </div>

        {/* Transcript */}
        <div className="flex-1 overflow-y-auto space-y-3 sm:space-y-4 mb-4 sm:mb-6 min-h-0 scrollbar-thin">
          {(phase === "initializing" || phase === "ringing" || phase === "connected") && (
            <div
              className="text-center py-12 sm:py-16"
              style={{ color: "hsl(var(--muted-foreground))" }}
            >
              <Loader2
                className="w-8 h-8 sm:w-10 sm:h-10 mx-auto mb-4 animate-spin"
                style={{ color: "hsl(var(--muted-foreground) / 0.5)" }}
              />
              <p className="text-sm">
                {phase === "ringing" ? "Ringing AI Lawyer..." : "Connecting..."}
              </p>
            </div>
          )}

          {phase !== "initializing" && phase !== "ringing" && phase !== "connected" && turns.length === 0 && phase === "idle" && (
            <div
              className="text-center py-12 sm:py-16"
              style={{ color: "hsl(var(--muted-foreground))" }}
            >
              <FileText
                className="w-10 h-10 sm:w-12 sm:h-12 mx-auto mb-4"
                style={{ color: "hsl(var(--muted-foreground) / 0.4)" }}
                aria-hidden="true"
              />
              <p className="text-sm">Ask anything about your document.</p>
              <p className="text-xs mt-1.5 opacity-70">
                The microphone will open automatically after the AI speaks
              </p>
            </div>
          )}

          <AnimatePresence>
            {turns.map((turn) => (
              <motion.div
                key={turn.id}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                className={`flex ${
                  turn.role === "assistant" ? "justify-start" : "justify-end"
                }`}
              >
                <div
                  className={`max-w-[88%] sm:max-w-[80%] rounded-2xl px-4 sm:px-5 py-2.5 sm:py-3 text-sm leading-relaxed ${
                    turn.role === "assistant"
                      ? "rounded-tl-sm"
                      : "rounded-tr-sm"
                  }`}
                  style={{
                    backgroundColor:
                      turn.role === "assistant"
                        ? "hsl(var(--surface-container-high))"
                        : "hsl(var(--primary) / 0.12)",
                    color:
                      turn.role === "assistant"
                        ? "hsl(var(--foreground))"
                        : "hsl(var(--primary))",
                    wordBreak: "break-word",
                  }}
                >
                  <p>{turn.text}</p>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>

          {/* Thinking indicator */}
          {phase === "thinking" && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex justify-start"
            >
              <div
                className="rounded-2xl rounded-tl-sm px-4 sm:px-5 py-2.5 sm:py-3 flex items-center gap-2"
                style={{
                  backgroundColor: "hsl(var(--surface-container-high))",
                }}
              >
                <div className="flex gap-1" aria-hidden="true">
                  <div
                    className="w-2 h-2 rounded-full animate-bounce"
                    style={{
                      backgroundColor: "hsl(var(--muted-foreground))",
                      animationDelay: "0ms",
                    }}
                  />
                  <div
                    className="w-2 h-2 rounded-full animate-bounce"
                    style={{
                      backgroundColor: "hsl(var(--muted-foreground))",
                      animationDelay: "150ms",
                    }}
                  />
                  <div
                    className="w-2 h-2 rounded-full animate-bounce"
                    style={{
                      backgroundColor: "hsl(var(--muted-foreground))",
                      animationDelay: "300ms",
                    }}
                  />
                </div>
                <span className="sr-only">AI Lawyer is thinking</span>
              </div>
            </motion.div>
          )}

          <div ref={transcriptEndRef} />
        </div>

        {/* Error */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="mb-3 sm:mb-4 text-center text-xs sm:text-sm px-4 py-2.5 rounded-xl"
              style={{
                backgroundColor: "hsl(var(--destructive) / 0.1)",
                color: "hsl(var(--destructive))",
              }}
              role="alert"
              aria-live="assertive"
            >
              {error}
            </motion.div>
          )}
        </AnimatePresence>

        {/* Mic Button */}
        <div className="flex justify-center pb-6 sm:pb-8 pb-safe">
          <motion.button
            onClick={() => {
              if (phase === "idle") {
                void startRecording();
              } else if (phase === "recording") {
                stopRecording();
              }
            }}
            whileHover={{ scale: isBusy ? 1 : 1.05 }}
            whileTap={{ scale: isBusy ? 1 : 0.92 }}
            disabled={isBusy}
            className={`relative w-16 h-16 sm:w-20 sm:h-20 rounded-full flex items-center justify-center transition-all duration-300 focus:outline-none focus:ring-4 focus:ring-offset-2 focus:ring-offset-background ${
              phase === "recording"
                ? "focus:ring-[hsl(var(--destructive)/0.4)]"
                : "focus:ring-[hsl(var(--primary)/0.4)]"
            } ${phase === "recording" ? "ring-4" : ""} ${
              isBusy ? "opacity-60 cursor-not-allowed" : "cursor-pointer"
            }`}
            style={{
              backgroundColor:
                phase === "recording"
                  ? "hsl(var(--destructive))"
                  : "hsl(var(--primary))",
              boxShadow:
                phase === "recording"
                  ? "0 0 40px hsl(var(--destructive) / 0.4)"
                  : "0 0 40px hsl(var(--primary) / 0.3)",
            }}
            aria-label={
              phase === "recording" ? "Stop recording" : "Start recording"
            }
            aria-pressed={phase === "recording"}
            tabIndex={0}
          >
            <Mic
              className="w-7 h-7 sm:w-8 sm:h-8"
              style={{ color: "hsl(var(--primary-foreground))" }}
              aria-hidden="true"
            />

            {/* Pulse ring when recording */}
            {phase === "recording" && (
              <motion.div
                className="absolute inset-0 rounded-full"
                style={{
                  border: "2px solid hsl(var(--destructive-foreground) / 0.5)",
                }}
                animate={{ scale: [1, 1.5, 1], opacity: [0.5, 0, 0.5] }}
                transition={{ duration: 1.5, repeat: Infinity }}
                aria-hidden="true"
              />
            )}
          </motion.button>
        </div>

        {/* Keyboard hint */}
        <div className="text-center pb-2">
              <p
            className="text-[10px] sm:text-xs opacity-50"
            style={{ color: "hsl(var(--muted-foreground))" }}
          >
            Tap once to speak. Recording stops after silence.
          </p>
        </div>
      </div>
    </div>
  );
}
