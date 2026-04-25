"""FastAPI application entrypoint."""

import asyncio
import os
import tempfile
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import BackgroundTasks, Depends, FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from firebase_admin import firestore

from src.config import get_settings
from src.graph.legal_graph import run_analysis
from src.models import (
    DocumentStatus,
    HealthResponse,
    UploadResponse,
)
from src.utils.auth import verify_firebase_token
from src.utils.firebase_client import get_firestore, get_storage_bucket, initialize_firebase
from src.utils.observability import configure_logging, get_logger
from src.routes import call as call_routes
from src.utils.sarvam_client import SarvamClient

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    logger.info("app.startup")
    try:
        initialize_firebase()
        logger.info("firebase.initialized")
    except Exception as e:
        logger.warning("firebase.init_failed", error=str(e))
    yield
    logger.info("app.shutdown")


settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(call_routes.router)


@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint. Verifies all external services."""
    services = {"api": "ok"}

    # Check Sarvam chat
    try:
        sarvam = SarvamClient()
        await sarvam.chat_completion(
            messages=[{"role": "user", "content": "Say 'ok'"}],
            max_tokens=10,
        )
        services["sarvam_chat"] = "ok"
        await sarvam.close()
    except Exception as e:
        services["sarvam_chat"] = f"error: {str(e)[:50]}"

    # Check Firebase
    try:
        db = get_firestore()
        db.collection("_health").document("check").get()
        services["firebase"] = "ok"
    except Exception as e:
        services["firebase"] = f"error: {str(e)[:50]}"

    all_ok = all(v == "ok" for v in services.values())
    return HealthResponse(
        status="healthy" if all_ok else "degraded",
        version=settings.app_version,
        services=services,
    )


@app.post("/upload", response_model=UploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    user_id: str = Form(...),
    language: str = Form("en"),
    doc_type: str = Form("auto"),
    token_payload: dict = Depends(verify_firebase_token),
) -> UploadResponse:
    """Upload a document and trigger analysis."""
    # Verify user_id matches the authenticated user (or allow anonymous)
    auth_uid = token_payload.get("uid", "anonymous")
    if auth_uid != "anonymous" and auth_uid != user_id:
        raise HTTPException(403, "user_id does not match authenticated user")

    if file.size and file.size > settings.max_file_size_mb * 1024 * 1024:
        raise HTTPException(413, f"File exceeds {settings.max_file_size_mb}MB limit")

    if language not in settings.supported_languages:
        language = settings.default_language

    doc_id = f"doc_{user_id}_{file.filename.replace(' ', '_').replace('.', '_')}_{int(time.time())}"
    bucket = get_storage_bucket()
    blob = bucket.blob(f"documents/{user_id}/{doc_id}/{file.filename}")

    content = await file.read()
    bucket = get_storage_bucket()
    blob = bucket.blob(f"documents/{user_id}/{doc_id}/{file.filename}")

    # Offload blocking Firebase upload to thread pool
    await asyncio.to_thread(
        blob.upload_from_string,
        content,
        content_type=file.content_type or "application/octet-stream",
    )

    # Save local temp file for parsing (offload blocking I/O)
    tmp_path = ""
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix)
    try:
        await asyncio.to_thread(tmp_file.write, content)
        tmp_path = tmp_file.name
    finally:
        tmp_file.close()

    # Save metadata to Firestore
    db = get_firestore()
    doc_ref = db.collection("users").document(user_id).collection("documents").document(doc_id)
    doc_ref.set({
        "doc_id": doc_id,
        "user_id": user_id,
        "file_name": file.filename,
        "file_path": blob.name,
        "file_size_bytes": len(content),
        "mime_type": file.content_type or "application/octet-stream",
        "uploaded_at": firestore.SERVER_TIMESTAMP,
        "status": DocumentStatus.ANALYZING.value,
        "language_detected": language,
        "doc_type": None if doc_type == "auto" else doc_type,
    })

    # Trigger analysis in background
    # NOTE: FastAPI BackgroundTasks may be killed on serverless platforms (Cloud Run)
    # immediately after the HTTP response. For production serverless deployments,
    # migrate to Cloud Tasks / Pub/Sub to guarantee completion.
    background_tasks.add_task(
        _run_analysis_and_cleanup,
        doc_id=doc_id,
        user_id=user_id,
        file_path=tmp_path,
        original_filename=file.filename,
        language=language,
        doc_type_override=None if doc_type == "auto" else doc_type,
    )

    logger.info("document.uploaded_and_queued", doc_id=doc_id, user_id=user_id, doc_type=doc_type)
    return UploadResponse(
        doc_id=doc_id,
        status="analyzing",
        message="Document uploaded. Analysis is running in the background.",
    )


async def _run_analysis_and_cleanup(
    doc_id: str,
    user_id: str,
    file_path: str,
    original_filename: str,
    language: str,
    doc_type_override: str | None,
) -> None:
    """Run analysis and clean up temp files afterwards."""
    try:
        await run_analysis(
            doc_id=doc_id,
            user_id=user_id,
            file_path=file_path,
            original_filename=original_filename,
            language=language,
            doc_type_override=doc_type_override,
        )
    finally:
        # Clean up temp upload file
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
                logger.info("temp_file.cleaned", file_path=file_path)
            except OSError as e:
                logger.warning("temp_file.cleanup_failed", file_path=file_path, error=str(e))


def _serialize_firestore_value(value):
    """Recursively convert Firestore values to JSON-serializable types."""
    from google.api_core.datetime_helpers import DatetimeWithNanoseconds
    import datetime

    if isinstance(value, DatetimeWithNanoseconds) or isinstance(value, datetime.datetime):
        return value.isoformat()
    if isinstance(value, dict):
        return {k: _serialize_firestore_value(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_serialize_firestore_value(v) for v in value]
    return value


@app.get("/documents/{user_id}")
async def list_documents(
    user_id: str,
    token_payload: dict = Depends(verify_firebase_token),
) -> JSONResponse:
    """List recent documents for the authenticated user."""
    auth_uid = token_payload.get("uid", "anonymous")
    if auth_uid != "anonymous" and auth_uid != user_id:
        raise HTTPException(403, "Cannot access another user's documents")

    db = get_firestore()
    docs = (
        db.collection("users")
        .document(user_id)
        .collection("documents")
        .order_by("uploaded_at", direction=firestore.Query.DESCENDING)
        .limit(25)
        .stream()
    )

    documents = []
    for doc in docs:
        data = doc.to_dict() or {}
        data.setdefault("doc_id", doc.id)
        documents.append(_serialize_firestore_value(data))

    return JSONResponse(content={"documents": documents})


@app.get("/status/{user_id}/{doc_id}")
async def document_status(
    user_id: str,
    doc_id: str,
    token_payload: dict = Depends(verify_firebase_token),
) -> JSONResponse:
    """Get document analysis status."""
    # Verify user can only access their own documents
    auth_uid = token_payload.get("uid", "anonymous")
    if auth_uid != "anonymous" and auth_uid != user_id:
        raise HTTPException(403, "Cannot access another user's documents")

    db = get_firestore()
    doc_ref = db.collection("users").document(user_id).collection("documents").document(doc_id)
    doc = doc_ref.get()
    if not doc.exists:
        raise HTTPException(404, "Document not found")
    data = doc.to_dict()
    serialized = _serialize_firestore_value(data)
    return JSONResponse(content=serialized)


@app.post("/analyze")
async def analyze_document(
    doc_id: str = Form(...),
    user_id: str = Form(...),
    file_path: str = Form(...),
    original_filename: str = Form(...),
    language: str = Form("en"),
    doc_type: str = Form("auto"),
    token_payload: dict = Depends(verify_firebase_token),
):
    """Directly trigger analysis (for testing/debugging)."""
    auth_uid = token_payload.get("uid", "anonymous")
    if auth_uid != "anonymous" and auth_uid != user_id:
        raise HTTPException(403, "user_id does not match authenticated user")

    result = await run_analysis(
        doc_id=doc_id,
        user_id=user_id,
        file_path=file_path,
        original_filename=original_filename,
        language=language,
        doc_type_override=None if doc_type == "auto" else doc_type,
    )
    return {
        "doc_id": doc_id,
        "status": "completed",
        "doc_type": result.get("doc_type"),
        "jurisdiction": result.get("jurisdiction"),
        "redlines": len(result.get("redlines", [])),
        "disagreements": len(result.get("disagreements", [])),
        "cost_usd": result.get("cost_usd"),
        "latency_ms": result.get("latency_ms"),
        "redline_pdf_url": result.get("redline_pdf_url"),
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("src.main:app", host=settings.host, port=settings.port, reload=settings.debug)
