import { auth } from "@/lib/firebase";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function getAuthToken(): Promise<string> {
  if (typeof window === "undefined") return "anonymous";

  if (!auth || typeof auth.onAuthStateChanged !== "function") {
    return "anonymous";
  }

  const user = auth.currentUser;
  if (!user) return "anonymous";

  try {
    return await user.getIdToken();
  } catch {
    return "anonymous";
  }
}

export async function uploadDocument(
  file: File,
  userId: string,
  language: string = "en",
  docType: string = "auto"
) {
  const token = await getAuthToken();
  const formData = new FormData();
  formData.append("file", file);
  formData.append("user_id", userId);
  formData.append("language", language);
  if (docType && docType !== "auto") {
    formData.append("doc_type", docType);
  }

  const resp = await fetch(`${API_BASE}/upload`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
    body: formData,
  });

  if (!resp.ok) {
    throw new Error(`Upload failed: ${resp.status}`);
  }

  return resp.json();
}

export async function getDocumentStatus(userId: string, docId: string) {
  const token = await getAuthToken();
  const resp = await fetch(`${API_BASE}/status/${userId}/${docId}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
  if (!resp.ok) {
    throw new Error(`Status check failed: ${resp.status}`);
  }
  return resp.json();
}

export async function listDocuments(userId: string) {
  const token = await getAuthToken();
  const resp = await fetch(`${API_BASE}/documents/${userId}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
  if (!resp.ok) {
    throw new Error(`Document list failed: ${resp.status}`);
  }
  return resp.json() as Promise<{ documents: unknown[] }>;
}

export async function analyzeDocument(
  docId: string,
  userId: string,
  filePath: string,
  originalFilename: string,
  language: string = "en",
  docType: string = "auto"
) {
  const token = await getAuthToken();
  const formData = new FormData();
  formData.append("doc_id", docId);
  formData.append("user_id", userId);
  formData.append("file_path", filePath);
  formData.append("original_filename", originalFilename);
  formData.append("language", language);
  if (docType && docType !== "auto") {
    formData.append("doc_type", docType);
  }

  const resp = await fetch(`${API_BASE}/analyze`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
    body: formData,
  });

  if (!resp.ok) {
    throw new Error(`Analysis failed: ${resp.status}`);
  }

  return resp.json();
}

// ------------------------------------------------------------------
// Call API
// ------------------------------------------------------------------

export async function createCallSession(docId?: string, language: string = "en") {
  const token = await getAuthToken();
  const resp = await fetch(`${API_BASE}/call/sessions`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ doc_id: docId, language }),
  });
  if (!resp.ok) {
    throw new Error(`Call session failed: ${resp.status}`);
  }
  return resp.json() as Promise<{
    session_id: string;
    status: string;
    language: string;
    welcome_audio_url?: string;
  }>;
}

export async function sendCallTurn(sessionId: string, audioBlob: Blob) {
  const token = await getAuthToken();
  const formData = new FormData();
  const mimeType = audioBlob.type.split(";")[0];
  const extension =
    mimeType === "audio/mp4"
      ? "mp4"
      : mimeType === "audio/mpeg"
      ? "mp3"
      : mimeType === "audio/wav"
      ? "wav"
      : "webm";
  formData.append("audio", audioBlob, `recording.${extension}`);

  const resp = await fetch(`${API_BASE}/call/sessions/${sessionId}/turn`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
    body: formData,
  });
  if (!resp.ok) {
    throw new Error(`Call turn failed: ${resp.status}`);
  }
  return resp.json() as Promise<{
    turn_id: string;
    role: string;
    text: string;
    user_text: string;
    detected_language: string;
    audio_url?: string;
    latency_ms: number;
    cost_usd: number;
  }>;
}

export async function fetchCallSession(sessionId: string) {
  const token = await getAuthToken();
  const resp = await fetch(`${API_BASE}/call/sessions/${sessionId}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
  if (!resp.ok) {
    throw new Error(`Fetch session failed: ${resp.status}`);
  }
  return resp.json();
}

export async function endCallSession(sessionId: string) {
  const token = await getAuthToken();
  const resp = await fetch(`${API_BASE}/call/sessions/${sessionId}/end`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
  if (!resp.ok) {
    throw new Error(`End session failed: ${resp.status}`);
  }
  return resp.json();
}
