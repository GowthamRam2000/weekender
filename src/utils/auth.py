"""Firebase authentication dependency for FastAPI endpoints."""

from fastapi import Header, HTTPException, Request
from firebase_admin import auth

from src.utils.observability import get_logger

logger = get_logger(__name__)


async def verify_firebase_token(
    authorization: str | None = Header(None),
) -> dict:
    """Verify Firebase ID token from Authorization header.

    Supports:
    - Authenticated users: "Bearer <firebase_id_token>"
    - Anonymous users: "Bearer anonymous" (for demo/unauthenticated usage)

    Returns the decoded token payload, or a minimal anonymous payload.
    Raises HTTPException 401 for invalid tokens.
    """
    if not authorization:
        raise HTTPException(401, "Missing Authorization header")

    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(401, "Invalid Authorization header format. Expected: Bearer <token>")

    token = parts[1]

    # Allow anonymous usage for demo
    if token == "anonymous":
        return {"uid": "anonymous", "anonymous": True}

    try:
        decoded = auth.verify_id_token(token)
        return decoded
    except auth.InvalidIdTokenError:
        raise HTTPException(401, "Invalid Firebase ID token")
    except auth.ExpiredIdTokenError:
        raise HTTPException(401, "Firebase ID token expired")
    except Exception as e:
        logger.warning("auth.token_verify_failed", error=str(e))
        raise HTTPException(401, "Token verification failed")
