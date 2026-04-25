# Nyaya

AI-powered multilingual contract analysis and voice legal assistant for India. Upload a contract, get a redlined PDF with every risk flagged, explained, and fixed — in under a minute. Then talk to your AI lawyer about it in your own language.

**Supported languages:** English · हिन्दी · தமிழ் · తెలుగు · বাংলা

---

## Features

- **Multi-Agent Analysis** — Four specialist AI agents (General Counsel, Corporate, IP, Compliance) review every clause in parallel
- **Redlined PDF** — Downloadable PDF with color-coded risk badges, proposed edits, rationales, and legal citations
- **Voice Conversations** — Call your AI lawyer and ask questions by voice in any supported language
- **Indian Law Focus** — Tuned for Indian Contract Act, DPDP Act 2023, RBI norms, SEBI, GST, labour laws, POSH, RERA, and more
- **25+ Document Types** — NDAs, employment contracts, rent agreements, SaaS agreements, partnership deeds, MOUs, loan agreements, and more
- **Code-Switching Support** — Handles Hinglish, Tanglish, and other mixed-language speech naturally
- **Cost-Effective** — Under $0.10 (≈₹8) per document, under 60 seconds

---

## Architecture

```
┌─────────────────┐     ┌──────────────────────────────────────────┐
│   Next.js 15    │────▶│           FastAPI Backend                │
│   (Vercel)      │     │           (Cloud Run)                    │
│                 │     │                                          │
│  • Dashboard    │     │  • Sarvam Vision OCR (document parse)    │
│  • Review UI    │     │  • LangGraph agent pipeline              │
│  • Voice Call   │     │  • 4 parallel specialist agents          │
│  • i18n (5 langs)│    │  • Reconciliation engine                 │
└─────────────────┘     │  • Redlined PDF generation               │
                        │  • STT → LLM → TTS voice pipeline        │
                        └──────────────┬───────────────────────────┘
                                       │
                          ┌────────────┴─────────────┐
                          │      Firebase            │
                          │  • Firestore (metadata)  │
                          │  • Storage (docs/audio)  │
                          │  • Auth (Google Sign-In) │
                          └──────────────────────────┘
```

### Backend Pipeline

1. **Parse** — Sarvam Vision OCR extracts text from PDF/DOCX into structured markdown
2. **Classify** — Heuristic keyword scoring detects document type and jurisdiction (100+ multilingual keywords)
3. **Analyze** — Four agents run in parallel via LangGraph, each with a specialized system prompt
4. **Reconcile** — Merge findings, resolve conflicts, detect disagreements
5. **Generate** — Create formatted redlined PDF with risk-colored annotations
6. **Save** — Persist results to Firestore with signed URL delivery

### Voice Call Pipeline

```
User Audio → STT (Sarvam saaras:v3) → LLM (Sarvam 105B) → TTS (Sarvam bulbul:v3) → Audio Playback
```

---

## Quick Start

### Prerequisites

- Python 3.14+
- Node.js 18+
- [uv](https://docs.astral.sh/uv/) package manager
- Firebase project with Auth, Firestore, and Storage enabled
- Sarvam AI API key

### Backend

```bash
cd backend

# Install dependencies
uv sync

# Copy and configure environment
cp .env.example .env

# Run the server
uv run python -m src.main
```

The API will be available at `http://localhost:8000`.

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Copy and configure environment
cp .env.example .env

# Run the dev server
npm run dev
```

The app will be available at `http://localhost:3000`.

---

## Environment Variables

### Backend (`.env`)

| Variable | Description | Default |
|----------|-------------|---------|
| `SARVAM_API_KEY` | Sarvam AI API key | (required) |
| `SARVAM_CHAT_MODEL` | LLM model name | `sarvam-105b` |
| `SARVAM_CHAT_URL` | Chat completions endpoint | Sarvam API URL |
| `SARVAM_VISION_URL` | Document intelligence endpoint | Sarvam API URL |
| `SARVAM_TIMEOUT` | API timeout in seconds | `120` |
| `FIREBASE_PROJECT_ID` | Firebase project ID | (required) |
| `FIREBASE_STORAGE_BUCKET` | Firebase Storage bucket | (required) |
| `FIREBASE_CREDENTIALS_PATH` | Path to service account JSON | (required) |
| `APP_DEBUG` | Enable debug logging | `false` |
| `APP_PORT` | Server port | `8000` |
| `APP_HOST` | Server host | `0.0.0.0` |
| `MAX_FILE_SIZE_MB` | Max upload size | `50` |
| `DEFAULT_LANGUAGE` | Default output language | `en` |
| `AGENT_TEMPERATURE` | LLM temperature | `0.1` |
| `AGENT_MAX_TOKENS` | Max tokens per agent | `4096` |
| `MIN_CONFIDENCE_THRESHOLD` | Minimum confidence score | `0.7` |

### Frontend (`.env`)

| Variable | Description |
|----------|-------------|
| `NEXT_PUBLIC_API_URL` | Backend API URL |
| `NEXT_PUBLIC_FIREBASE_API_KEY` | Firebase Web API key |
| `NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN` | Firebase Auth domain |
| `NEXT_PUBLIC_FIREBASE_PROJECT_ID` | Firebase project ID |
| `NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET` | Firebase Storage bucket |
| `NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID` | Firebase messaging sender ID |
| `NEXT_PUBLIC_FIREBASE_APP_ID` | Firebase app ID |

---

## API Endpoints

### Documents

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/documents/upload` | Upload a document for analysis |
| `GET` | `/documents/{id}` | Get document status and metadata |
| `GET` | `/documents/{id}/pdf` | Download the redlined PDF |

### Voice Calls

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/call/sessions` | Create a new call session |
| `POST` | `/call/sessions/{id}/turn` | Send audio, get AI response |
| `GET` | `/call/sessions/{id}` | Get session transcript |
| `POST` | `/call/sessions/{id}/end` | End the call session |

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Check Sarvam + Firebase connectivity |

---

## Supported Document Types

Employment contracts, rent agreements, sale deeds, vendor agreements, NDAs, MNDAs, partnership deeds, MOUs, LOIs, SaaS agreements, API agreements, IP assignments, licensing agreements, franchise agreements, loan/financing agreements, construction contracts, power of attorney, shareholder agreements, investment agreements, and more.

## Supported Jurisdictions

India (default), United States, United Kingdom, Singapore, UAE

---

## Agent Roles

| Agent | Focus |
|-------|-------|
| **General Counsel** | Holistic risk framing, strategic assessment, structural issues, deal-breakers |
| **Corporate** | Liability caps, indemnification, auto-renewal, termination rights, payment terms, ROC compliance |
| **IP Specialist** | Work-for-hire, IP ownership, licensing scope, background IP, moral rights, open-source contamination |
| **Compliance** | DPDP Act 2023, GDPR, SOC2, CCPA, RBI norms, SEBI, GST, labour laws, POSH |

---

## Running Tests

```bash
# Backend tests
cd backend
uv run pytest

# Frontend linting and type checking
cd frontend
npm run lint
npm run typecheck
```

---

## Deployment

### Backend (Cloud Run)

```bash
gcloud run deploy nyaya-backend \
  --source . \
  --region us-central1 \
  --set-env-vars APP_DEBUG=false
```

### Frontend (Vercel)

```bash
vercel deploy --prod
```

Or connect your repository to Vercel for automatic deployments on push.

---

## Project Structure

```
├── src/                        # Backend source
│   ├── agents/                 # Specialist agents + orchestrator
│   ├── generators/             # Redlined PDF generation
│   ├── graph/                  # LangGraph pipeline
│   ├── i18n/                   # Multilingual prompts
│   ├── models/                 # Pydantic data models
│   ├── parsers/                # Document parsing + chunking
│   ├── routes/                 # FastAPI route handlers
│   ├── services/               # Business logic (calls, etc.)
│   └── utils/                  # Auth, Firebase, observability
├── frontend/
│   └── src/
│       ├── app/[locale]/       # Next.js pages (i18n routes)
│       ├── components/         # React components
│       ├── i18n/               # Internationalization config
│       ├── lib/                # API helpers + Firebase client
│       └── messages/           # Translation files (5 languages)
├── backend/
│   └── tests/                  # Backend test suite
├── pyproject.toml              # Python dependencies
└── package.json                # Root package config
```

---

## License

Apache 2.0

---

> **Disclaimer:** Nyaya is a document analysis tool, not a substitute for professional legal advice. Always consult a qualified attorney for legal matters.
