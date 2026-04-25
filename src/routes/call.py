"""FastAPI routes for AI Lawyer voice call sessions."""

from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from src.models.call import CreateSessionRequest, CreateSessionResponse, SessionHistoryResponse, TurnResponse
from src.services.call_service import CallService
from src.utils.auth import verify_firebase_token

router = APIRouter(prefix="/call", tags=["call"])


@router.post("/sessions", response_model=CreateSessionResponse)
async def create_session(
    body: CreateSessionRequest,
    token_payload: dict = Depends(verify_firebase_token),
) -> CreateSessionResponse:
    """Create a new voice call session."""
    auth_uid = token_payload.get("uid", "anonymous")
    if auth_uid == "anonymous":
        raise HTTPException(401, "Authentication required for voice calls")

    service = CallService()
    session, welcome_audio_url = await service.create_session(
        user_id=auth_uid,
        doc_id=body.doc_id,
        language=body.language,
    )
    return CreateSessionResponse(
        session_id=session.session_id,
        status=session.status.value,
        language=session.language,
        welcome_audio_url=welcome_audio_url,
    )


@router.post("/sessions/{session_id}/turn")
async def process_turn(
    session_id: str,
    audio: UploadFile = File(...),
    token_payload: dict = Depends(verify_firebase_token),
) -> TurnResponse:
    """Process a user audio turn and return the AI lawyer response."""
    auth_uid = token_payload.get("uid", "anonymous")
    if auth_uid == "anonymous":
        raise HTTPException(401, "Authentication required for voice calls")

    if not audio.content_type or not audio.content_type.startswith("audio/"):
        raise HTTPException(400, "Uploaded file must be an audio file")

    audio_bytes = await audio.read()
    if len(audio_bytes) == 0:
        raise HTTPException(400, "Audio file is empty")

    service = CallService()
    try:
        assistant_turn = await service.process_turn(
            session_id=session_id,
            user_id=auth_uid,
            audio_bytes=audio_bytes,
            audio_content_type=audio.content_type,
        )
    except ValueError as e:
        raise HTTPException(404, str(e))
    except Exception as e:
        raise HTTPException(500, f"Turn processing failed: {e}")

    return TurnResponse(
        turn_id=assistant_turn.turn_id,
        role=assistant_turn.role,
        text=assistant_turn.text,
        user_text=assistant_turn.user_text or "",
        detected_language=assistant_turn.detected_language or "en",
        audio_url=assistant_turn.audio_url,
        latency_ms=assistant_turn.latency_ms,
        cost_usd=assistant_turn.cost_usd,
    )


@router.get("/sessions/{session_id}", response_model=SessionHistoryResponse)
async def get_session(
    session_id: str,
    token_payload: dict = Depends(verify_firebase_token),
) -> SessionHistoryResponse:
    """Get call session metadata and full transcript."""
    auth_uid = token_payload.get("uid", "anonymous")
    if auth_uid == "anonymous":
        raise HTTPException(401, "Authentication required")

    service = CallService()
    try:
        data = await service.get_session_history(session_id, auth_uid)
    except ValueError as e:
        raise HTTPException(404, str(e))

    return SessionHistoryResponse(
        session=data["session"],
        turns=data["turns"],
    )


@router.post("/sessions/{session_id}/end")
async def end_session(
    session_id: str,
    token_payload: dict = Depends(verify_firebase_token),
) -> dict[str, Any]:
    """End a call session."""
    auth_uid = token_payload.get("uid", "anonymous")
    if auth_uid == "anonymous":
        raise HTTPException(401, "Authentication required")

    service = CallService()
    try:
        session = await service.end_session(session_id, auth_uid)
    except ValueError as e:
        raise HTTPException(404, str(e))

    return {
        "session_id": session.session_id,
        "status": session.status.value,
        "ended_at": session.ended_at.isoformat() if session.ended_at else None,
    }
