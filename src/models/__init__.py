"""Pydantic models for the legal team domain."""

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class RiskRating(str, Enum):
    """Risk severity levels."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    OK = "ok"


class DocumentStatus(str, Enum):
    """Processing lifecycle states."""

    UPLOADED = "uploaded"
    PARSING = "parsing"
    ANALYZING = "analyzing"
    REDLINING = "redlining"
    COMPLETED = "completed"
    FAILED = "failed"


class Clause(BaseModel):
    """A single contract clause."""

    id: str
    text: str
    heading: Optional[str] = None
    page: int
    clause_type: Optional[str] = None  # inferred: termination, liability, ip, privacy...


class Citation(BaseModel):
    """Legal citation reference."""

    source: str
    url: Optional[str] = None
    jurisdiction: str = ""


class AgentOpinion(BaseModel):
    """Single agent's opinion on a clause."""

    agent_id: str
    risk_rating: RiskRating
    rationale: str
    confidence: float = Field(ge=0.0, le=1.0)
    citations: list[Citation] = Field(default_factory=list)


class Finding(BaseModel):
    """A single finding from an agent."""

    clause_id: str
    original_text: str
    proposed_text: str
    rationale: str
    risk_rating: RiskRating
    citations: list[Citation] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    is_disputed: bool = False


class AgentOutput(BaseModel):
    """Output from a specialist agent."""

    agent_id: str
    agent_name: str
    findings: list[Finding] = Field(default_factory=list)
    overall_assessment: str = ""
    confidence: float = Field(ge=0.0, le=1.0)
    tokens_used: int = 0
    cost_usd: float = 0.0
    latency_ms: int = 0


class Disagreement(BaseModel):
    """Disagreement between agents on a clause."""

    clause_id: str
    opinions: list[AgentOpinion] = Field(default_factory=list)
    gc_override: Optional[str] = None
    clause_text: str = ""


class Redline(BaseModel):
    """A single redline change."""

    clause_id: str
    change_type: str  # add, delete, modify
    original: str
    proposed: str
    rationale: str
    risk_rating: RiskRating
    citations: list[Citation] = Field(default_factory=list)
    warning_banner: str = "THIS IS NOT LEGAL ADVICE."
    agents_involved: list[str] = Field(default_factory=list)


class RiskSummary(BaseModel):
    """Aggregated risk summary."""

    critical_count: int = 0
    high_count: int = 0
    medium_count: int = 0
    low_count: int = 0
    ok_count: int = 0
    overall_assessment: str = ""


class DocumentMetadata(BaseModel):
    """Document metadata stored in Firestore."""

    doc_id: str
    user_id: str
    file_name: str
    file_path: str
    file_size_bytes: int
    mime_type: str
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    status: DocumentStatus = DocumentStatus.UPLOADED
    language_detected: Optional[str] = None
    doc_type: Optional[str] = None
    jurisdiction: Optional[str] = None
    agents_spawned: list[str] = Field(default_factory=list)
    agent_outputs: dict[str, AgentOutput] = Field(default_factory=dict)
    disagreements: list[Disagreement] = Field(default_factory=list)
    redlines: list[Redline] = Field(default_factory=list)
    redline_pdf_url: Optional[str] = None
    risk_summary: Optional[RiskSummary] = None
    trace_id: str = ""
    cost_usd: float = 0.0
    latency_ms: int = 0


class UploadResponse(BaseModel):
    """Response from document upload endpoint."""

    doc_id: str
    status: str
    message: str


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    version: str
    services: dict[str, str]


# Re-export call models for convenience
from src.models.call import (  # noqa: E402
    CallSession,
    CallStatus,
    CallTurn,
    CreateSessionRequest,
    CreateSessionResponse,
    SessionHistoryResponse,
    TurnResponse,
)
