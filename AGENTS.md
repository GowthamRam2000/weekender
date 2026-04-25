# 40AI Legal Team

Autonomous AI Legal Team powered by Sarvam 105B for contract analysis, risk detection, and redline generation across English + 4 Indic languages (Hindi, Tamil, Telugu, Bengali).

## Architecture

- **Backend**: FastAPI + LangGraph agents + Sarvam 105B / Vision APIs
- **Frontend**: Next.js 15 + next-intl + Firebase Auth
- **Storage**: Firebase Storage (docs), Firestore (metadata + memory)
- **Deployment**: Vercel (frontend) + Cloud Run (backend)

## Quick Start

```bash
# Backend
cd backend
uv sync
uv run python -m src.main

# Frontend
cd frontend
npm install
npm run dev
```

## Environment Variables

Copy `.env.example` to `.env` and fill in your keys.

## Scoring Targets

| Parameter | Target |
|-----------|--------|
| Working Product | L5 — Real redlined PDF output autonomously |
| Agent Org | L5 — Emergent org with dynamic spawning |
| Observability | L5 — Trace trees, cost per step, diff runs |
| Eval & Iteration | L5 — Closed-loop with automated evals |
| Memory | L5 — Hierarchical (working + episodic + semantic) |
| Cost/Latency | L5 — <$0.10, <1min per doc |
| Management UI | L5 — Non-eng onboards agent in <10min |

## License

Apache 2.0
