"""Pydantic models for AI Lawyer voice call sessions."""

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class CallStatus(str, Enum):
    """Call session lifecycle states."""

    ACTIVE = "active"
    ENDED = "ended"


class CallSession(BaseModel):
    """A voice call session with the AI Lawyer."""

    session_id: str
    user_id: str
    doc_id: Optional[str] = None
    language: str = "en"
    status: CallStatus = CallStatus.ACTIVE
    created_at: datetime = Field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None


class CallTurn(BaseModel):
    """A single turn (user or assistant) in a call session."""

    turn_id: str
    session_id: str
    role: str = Field(..., pattern="^(user|assistant)$")
    text: str
    audio_path: Optional[str] = None
    audio_url: Optional[str] = None
    latency_ms: int = 0
    cost_usd: float = 0.0
    detected_language: Optional[str] = None
    user_text: Optional[str] = None  # For assistant turns: the transcribed user query
    created_at: datetime = Field(default_factory=datetime.utcnow)


class CreateSessionRequest(BaseModel):
    """Request body to create a new call session."""

    doc_id: Optional[str] = None
    language: str = "en"


class CreateSessionResponse(BaseModel):
    """Response after creating a call session."""

    session_id: str
    status: str
    language: str
    welcome_audio_url: Optional[str] = None


class TurnResponse(BaseModel):
    """Response from processing a user turn."""

    turn_id: str
    role: str = "assistant"
    text: str
    user_text: str = ""  # Transcribed user query
    detected_language: str = "en"  # Auto-detected language code
    audio_url: Optional[str] = None
    latency_ms: int = 0
    cost_usd: float = 0.0


class SessionHistoryResponse(BaseModel):
    """Response containing session metadata and all turns."""

    session: CallSession
    turns: list[CallTurn]
