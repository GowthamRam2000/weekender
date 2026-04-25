# Revised Plan: AI Lawyer Voice Call (No RAG, No Context7)

## Core Experience
1. User **uploads a document** (already works)
2. User clicks **"Talk to AI Lawyer"** on dashboard
3. User is in a **voice call** — speaks in English / Hindi / Tamil / Telugu / Bengali
4. AI Lawyer **reads the document from Firestore**, answers questions about it in the same language, with voice

## Pipeline Per Turn
```
User Audio Blob
    → STT (Sarvam saaras:v3)  [transcribes in user's language]
    → Fetch Document from Firestore (parsed_markdown, redlines, risk_summary)
    → LLM (Sarvam 105B)  [lawyer persona + full doc context + chat history]
    → TTS (Sarvam bulbul:v3)  [responds in user's language]
    → Auto-play voice + show text transcript
```

## Why No RAG / Context7
- The document is already parsed and stored in Firestore (`parsed_markdown`, `clauses`, `redlines`)
- We simply **fetch the doc by ID** and inject it into the LLM prompt
- If the document is too long for the token limit, we truncate the markdown
- Context7 is external — user handles it separately if needed

## Backend Architecture

### New Files
- `src/services/call_service.py` — Turn processing pipeline
- `src/routes/call.py` — FastAPI endpoints

### Endpoints
| Endpoint | Purpose |
|----------|---------|
| `POST /call/sessions` | Create call session (optionally linked to doc_id + language) |
| `POST /call/sessions/{id}/turn` | Send audio blob, get AI text + audio URL |
| `GET /call/sessions/{id}` | Get session + all turns (transcript) |
| `POST /call/sessions/{id}/end` | End session |

### Call Service Steps
1. Save user audio to Firebase Storage
2. **STT**: `SarvamClient.transcribe_audio()` → text
3. **Fetch Doc**: From Firestore `users/{uid}/documents/{doc_id}` → get `parsed_markdown`, `redlines`, `risk_summary`
4. **Build Prompt**:
   - System: "You are an Indian AI Lawyer. Answer ONLY based on the provided document. Speak in {language}."
   - Context: Document markdown (truncated to fit token limit)
   - History: Last 4 turns from Firestore
   - User: Transcribed query
5. **LLM**: `SarvamClient.chat_completion_text()` → response text
6. **TTS**: `SarvamClient.synthesize_speech()` → audio bytes
7. Save AI audio to Firebase Storage, generate signed URL
8. Persist both turns to Firestore subcollection `call_sessions/{sid}/turns`
9. Return `{ text, audio_url, latency_ms }`

## Frontend Architecture

### New Files
- `app/[locale]/call/page.tsx` — Full-screen call page
- `components/call/MicButton.tsx` — Press-and-hold mic
- `components/call/AudioPlayer.tsx` — Auto-play AI responses
- `components/call/CallTranscript.tsx` — Scrollable chat transcript

### User Flow
1. Dashboard shows **"Talk to AI Lawyer"** button
2. Call page opens
3. Language selector (defaults to current locale)
4. Optional doc picker: dropdown of user's uploaded documents
5. **Press Mic** → records via `MediaRecorder` (audio/webm)
6. **Release Mic** → POST audio blob to `/call/sessions/{sid}/turn`
7. Shows **"AI Lawyer is thinking..."**
8. Receives `{ text, audio_url }` → auto-plays audio, adds to transcript
9. User can ask follow-ups immediately

## Firestore Schema
```
users/{user_id}/
  call_sessions/{session_id}
    session_id, user_id, doc_id?, language, status, created_at

  call_sessions/{session_id}/turns/{turn_id}
    turn_id, role, text, audio_path, audio_url, latency_ms, created_at
```

## Language Mapping
| Lang | STT Code | TTS Voice | UI Label |
|------|----------|-----------|----------|
| en | en-IN | shubh | English |
| hi | hi-IN | neha | हिन्दी |
| ta | ta-IN | kavya | தமிழ் |
| te | te-IN | priya | తెలుగు |
| bn | bn-IN | ritu | বাংলা |

## Cost Estimate Per Turn
- STT: ~$0.001
- LLM (~1K tokens): ~$0.0005
- TTS: ~$0.001
- **Total: ~$0.003/turn**

## Implementation Order
1. `src/services/call_service.py`
2. `src/routes/call.py`
3. Wire into `src/main.py`
4. Frontend call page + components
5. Frontend API helpers
6. Dashboard button
