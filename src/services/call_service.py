"""AI Lawyer voice call service.

Processes a single turn:
  1. Save user audio to Firebase Storage
  2. STT (Sarvam saaras:v3)
  3. Fetch document from Firestore / Storage
  4. LLM (Sarvam 105B) with lawyer persona + doc context
  5. TTS (Sarvam bulbul:v3)
  6. Save AI audio, persist turns
"""

import asyncio
import os
import re
import tempfile
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional

import structlog
from firebase_admin import firestore

from src.config import get_settings
from src.models.call import CallSession, CallStatus, CallTurn
from src.parsers.document_parser import DocumentParser
from src.utils.firebase_client import get_firestore, get_storage_bucket
from src.utils.sarvam_client import SarvamClient

logger = structlog.get_logger()

# Language mappings
LANGUAGE_CODES = {
    "en": "en-IN",
    "hi": "hi-IN",
    "ta": "ta-IN",
    "te": "te-IN",
    "bn": "bn-IN",
}

LANGUAGE_DISPLAY_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu",
    "bn": "Bengali",
}

LAWYER_PROMPT = """You are an expert Indian AI Lawyer.

INSTRUCTIONS:
- Answer the user's question STRICTLY based on the provided document.
- If the answer is not in the document, say "I could not find that in your document."
- Speak in the user's language: {language}.
- Use simple, clear language. Explain legal jargon when needed.
- Be concise (2-4 sentences max).
- Always include the guardrail: {guardrail}
- Return only the final answer that should be shown and spoken to the user.
- Do not include analysis, steps, reasoning, internal instructions, markdown headings, or scratchpad text.

DOCUMENT CONTEXT:
{doc_context}
"""

GUARDRAILS = {
    "en": "This is not legal advice. Consult a licensed attorney before signing.",
    "hi": "यह कानूनी सलाह नहीं है। हस्ताक्षर करने से पहले एक लाइसेंस प्राप्त वकील से परामर्श करें।",
    "ta": "இது சட்ட ஆலோசனை அல்ல. கையொப்பமிடுவதற்கு முன் உரிமம் பெற்ற வழக்கறிஞரை அணுகவும்.",
    "te": "ఇది చట్టపరమైన సలహా కాదు. సంతకం చేయడానికి ముందు లైసెన్స్ పొందిన న్యాయవాదిని సంప్రదించండి.",
    "bn": "এটি আইনি পরামর্শ নয়। স্বাক্ষর করার আগে একজন লাইসেন্সপ্রাপ্ত আইনজীবীর সাথে পরামর্শ করুন।",
}

WELCOME_MESSAGES = {
    "en": "Hello, I'm your AI Lawyer. After the tone, say English, Hindi, Tamil, Telugu, or Bengali.",
    "hi": "नमस्ते, मैं आपका एआई वकील हूँ। आप कौन सी भाषा उपयोग करना चाहेंगे? आप अंग्रेजी, हिंदी, तमिल, तेलुगु या बंगाली कह सकते हैं।",
    "ta": "வணக்கம், நான் உங்கள் AI வழக்கறிஞர். நீங்கள் எந்த மொழியைப் பயன்படுத்த விரும்புகிறீர்கள்? ஆங்கிலம், இந்தி, தமிழ், தெலுங்கு அல்லது வங்காளம் என்று கூறலாம்.",
    "te": "నమస్తే, నేను మీ AI లాయర్. మీరు ఏ భాషను ఉపయోగించాలనుకుంటున్నారు? మీరు ఆంగ్లం, హిందీ, తమిళం, తెలుగు లేదా బెంగాలీ అని చెప్పవచ్చు.",
    "bn": "হ্যালো, আমি আপনার AI আইনজীবী। আপনি কোন ভাষা ব্যবহার করতে চান? আপনি ইংরেজি, হিন্দি, তামিল, তেলুগু বা বাংলা বলতে পারেন।",
}

LANGUAGE_ALIASES = {
    "en": ("english", "inglish", "इंग्लिश", "ஆங்கிலம்", "ఆంగ్లం", "ইংরেজি"),
    "hi": ("hindi", "hindee", "हिंदी", "हिन्दी", "இந்தி", "హిందీ", "হিন্দি"),
    "ta": ("tamil", "tamizh", "thamizh", "தமிழ்", "తమిళం", "তামিল"),
    "te": ("telugu", "తెలుగు", "தெலுங்கு", "তেলুগু"),
    "bn": ("bengali", "bangla", "বাংলা", "বাঙলা", "பெங்காலி", "బెంగాలీ"),
}

LANGUAGE_CONFIRMATIONS = {
    "en": "English is set. Ask me anything about your document.",
    "hi": "हिंदी सेट हो गई है। अब अपने दस्तावेज़ के बारे में सवाल पूछिए।",
    "ta": "தமிழ் அமைக்கப்பட்டது. இப்போது உங்கள் ஆவணம் பற்றி கேளுங்கள்.",
    "te": "తెలుగు సెట్ అయింది. ఇప్పుడు మీ పత్రం గురించి అడగండి.",
    "bn": "বাংলা সেট হয়েছে। এবার আপনার নথি সম্পর্কে প্রশ্ন করুন।",
}

LANGUAGE_RETRY_MESSAGES = {
    "en": "I did not catch the language. Please say English, Hindi, Tamil, Telugu, or Bengali.",
    "hi": "मुझे भाषा समझ नहीं आई। कृपया अंग्रेजी, हिंदी, तमिल, तेलुगु या बंगाली कहें।",
    "ta": "மொழி தெளிவாக கேட்கவில்லை. ஆங்கிலம், இந்தி, தமிழ், தெலுங்கு அல்லது வங்காளம் என்று சொல்லுங்கள்.",
    "te": "భాష స్పష్టంగా వినిపించలేదు. దయచేసి ఆంగ్లం, హిందీ, తమిళం, తెలుగు లేదా బెంగాలీ అని చెప్పండి.",
    "bn": "ভাষাটি পরিষ্কারভাবে বুঝিনি। দয়া করে ইংরেজি, হিন্দি, তামিল, তেলুগু বা বাংলা বলুন।",
}

NO_DOCUMENT_MESSAGES = {
    "en": "I could not find a document for this call. Open the call from a document review, or upload a document first. This is not legal advice. Consult a licensed attorney before signing.",
    "hi": "इस call के लिए कोई document नहीं मिला। पहले document upload करें या review page से call शुरू करें। यह कानूनी सलाह नहीं है। हस्ताक्षर करने से पहले एक लाइसेंस प्राप्त वकील से परामर्श करें।",
    "ta": "இந்த call-க்கு document கிடைக்கவில்லை. முதலில் document upload செய்யுங்கள் அல்லது review page-லிருந்து call தொடங்குங்கள். இது சட்ட ஆலோசனை அல்ல. கையொப்பமிடுவதற்கு முன் உரிமம் பெற்ற வழக்கறிஞரை அணுகவும்.",
    "te": "ఈ call కోసం document కనిపించలేదు. ముందుగా document upload చేయండి లేదా review page నుంచి call ప్రారంభించండి. ఇది చట్టపరమైన సలహా కాదు. సంతకం చేయడానికి ముందు లైసెన్స్ పొందిన న్యాయవాదిని సంప్రదించండి.",
    "bn": "এই call-এর জন্য কোনো document পাওয়া যায়নি। আগে document upload করুন বা review page থেকে call শুরু করুন। এটি আইনি পরামর্শ নয়। স্বাক্ষর করার আগে একজন লাইসেন্সপ্রাপ্ত আইনজীবীর সাথে পরামর্শ করুন।",
}

UNCLEAN_RESPONSE_FALLBACKS = {
    "en": "I could not produce a clean answer for that. Please ask again in one short question. This is not legal advice. Consult a licensed attorney before signing.",
    "hi": "मैं इसका साफ जवाब नहीं बना पाया। कृपया एक छोटा सवाल फिर से पूछें। यह कानूनी सलाह नहीं है। हस्ताक्षर करने से पहले एक लाइसेंस प्राप्त वकील से परामर्श करें।",
    "ta": "இதற்கு சுத்தமான பதில் உருவாக்க முடியவில்லை. ஒரு சுருக்கமான கேள்வியாக மீண்டும் கேளுங்கள். இது சட்ட ஆலோசனை அல்ல. கையொப்பமிடுவதற்கு முன் உரிமம் பெற்ற வழக்கறிஞரை அணுகவும்.",
    "te": "దీనికి స్పష్టమైన సమాధానం ఇవ్వలేకపోయాను. దయచేసి ఒక చిన్న ప్రశ్నగా మళ్లీ అడగండి. ఇది చట్టపరమైన సలహా కాదు. సంతకం చేయడానికి ముందు లైసెన్స్ పొందిన న్యాయవాదిని సంప్రదించండి.",
    "bn": "এর জন্য পরিষ্কার উত্তর তৈরি করতে পারিনি। দয়া করে একটি ছোট প্রশ্ন হিসেবে আবার জিজ্ঞেস করুন। এটি আইনি পরামর্শ নয়। স্বাক্ষর করার আগে একজন লাইসেন্সপ্রাপ্ত আইনজীবীর সাথে পরামর্শ করুন।",
}

REASONING_MARKERS = (
    "Analyze the User's Request",
    "Check the Document Context",
    "Formulate the Response Strategy",
    "Draft the",
    "Final Polish",
    "DOCUMENT CONTEXT",
    "internal instructions",
    "scratchpad",
)


class CallService:
    """Service for processing AI Lawyer voice call turns."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.max_doc_chars = 8000  # Approximate token limit headroom for LLM prompt

    # ------------------------------------------------------------------
    # Session Management
    # ------------------------------------------------------------------

    async def create_session(
        self,
        user_id: str,
        doc_id: Optional[str] = None,
        language: str = "en",
    ) -> tuple[CallSession, Optional[str]]:
        """Create a new call session in Firestore and optionally generate welcome TTS."""
        session_id = f"call_{user_id}_{int(time.time())}_{uuid.uuid4().hex[:6]}"
        resolved_doc_id = doc_id or self._resolve_latest_document_id(user_id)
        session = CallSession(
            session_id=session_id,
            user_id=user_id,
            doc_id=resolved_doc_id,
            language=language,
            status=CallStatus.ACTIVE,
        )

        db = get_firestore()
        ref = db.collection("users").document(user_id).collection("call_sessions").document(session_id)
        session_payload = session.model_dump(mode="json")
        session_payload["language_confirmed"] = False
        ref.set(session_payload)
        logger.info(
            "call.session.created",
            session_id=session_id,
            user_id=user_id,
            doc_id=resolved_doc_id,
        )

        # Generate welcome TTS in the session's default language
        welcome_audio_url: Optional[str] = None
        try:
            client = SarvamClient()
            welcome_text = WELCOME_MESSAGES.get(language, WELCOME_MESSAGES["en"])
            audio_bytes = await client.synthesize_speech(
                text=welcome_text,
                language=language,
            )
            welcome_path = f"calls/{user_id}/{session_id}/welcome.mp3"
            bucket = get_storage_bucket()
            blob = bucket.blob(welcome_path)
            await asyncio.to_thread(
                blob.upload_from_string,
                audio_bytes,
                content_type="audio/mpeg",
            )
            welcome_audio_url = blob.generate_signed_url(
                version="v4",
                expiration=timedelta(days=7),
                method="GET",
            )
            logger.info("call.welcome.generated", session_id=session_id, language=language)
            await client.close()
        except Exception as e:
            logger.warning("call.welcome.failed", session_id=session_id, error=str(e))

        return session, welcome_audio_url

    async def end_session(self, session_id: str, user_id: str) -> CallSession:
        """Mark a call session as ended."""
        db = get_firestore()
        ref = (
            db.collection("users")
            .document(user_id)
            .collection("call_sessions")
            .document(session_id)
        )
        doc = ref.get()
        if not doc.exists:
            raise ValueError("Session not found")

        ref.update({
            "status": CallStatus.ENDED.value,
            "ended_at": firestore.SERVER_TIMESTAMP,
        })
        logger.info("call.session.ended", session_id=session_id)
        return CallSession(**doc.to_dict())

    async def get_session_history(self, session_id: str, user_id: str) -> dict[str, Any]:
        """Return session metadata and all turns."""
        db = get_firestore()
        session_ref = (
            db.collection("users")
            .document(user_id)
            .collection("call_sessions")
            .document(session_id)
        )
        session_doc = session_ref.get()
        if not session_doc.exists:
            raise ValueError("Session not found")

        turns_ref = session_ref.collection("turns").order_by("created_at").stream()
        turns = [CallTurn(**t.to_dict()).model_dump(mode="json") for t in turns_ref]

        return {
            "session": session_doc.to_dict(),
            "turns": turns,
        }

    # ------------------------------------------------------------------
    # Turn Processing
    # ------------------------------------------------------------------

    async def process_turn(
        self,
        session_id: str,
        user_id: str,
        audio_bytes: bytes,
        audio_content_type: str = "audio/webm",
    ) -> CallTurn:
        """Process one user turn and return the assistant turn."""
        start_time = time.time()
        turn_id = f"turn_{int(time.time())}_{uuid.uuid4().hex[:6]}"

        # 1. Fetch session metadata
        db = get_firestore()
        session_ref = (
            db.collection("users")
            .document(user_id)
            .collection("call_sessions")
            .document(session_id)
        )
        session_doc = session_ref.get()
        if not session_doc.exists:
            raise ValueError("Session not found")

        session_data = session_doc.to_dict()
        doc_id = session_data.get("doc_id")
        session_language = session_data.get("language") or "en"
        language_confirmed = bool(session_data.get("language_confirmed", False))
        if session_language not in LANGUAGE_CODES:
            session_language = "en"

        # 2. Save user audio to Firebase Storage
        audio_content_type = self._normalize_audio_content_type(audio_content_type)
        user_audio_path = (
            f"calls/{user_id}/{session_id}/user_{turn_id}."
            f"{self._audio_extension(audio_content_type)}"
        )
        bucket = get_storage_bucket()
        user_blob = bucket.blob(user_audio_path)
        await asyncio.to_thread(
            user_blob.upload_from_string,
            audio_bytes,
            content_type=audio_content_type,
        )

        # 3. STT. Before language selection, let Saaras auto-detect; after
        # selection, bias STT toward the session language while allowing codemix.
        client = SarvamClient()
        user_text = ""
        detected_language = session_language if language_confirmed else "en"
        try:
            stt_result = await client.transcribe_audio(
                audio_bytes,
                language=session_language if language_confirmed else "auto",
                mode="codemix",
                content_type=audio_content_type,
            )
            user_text = stt_result.get("transcript", "")
            detected_language = stt_result.get("language", "en")
            logger.info(
                "call.stt.detected",
                session_id=session_id,
                detected_language=detected_language,
                transcript=user_text[:100],
            )
        except Exception as e:
            logger.error("call.stt.failed", session_id=session_id, error=str(e))

        active_language = session_language if language_confirmed else detected_language

        # The first spoken turn is reserved for language selection. This keeps
        # Hinglish/Tanglish questions from being misclassified as English later.
        if not language_confirmed:
            requested_language = self._extract_requested_language(user_text) or (
                detected_language
                if detected_language in LANGUAGE_CODES and detected_language != "en"
                else None
            )
            if requested_language:
                active_language = requested_language
                session_ref.update({
                    "language": active_language,
                    "language_confirmed": True,
                })
                logger.info(
                    "call.language.confirmed",
                    session_id=session_id,
                    language=active_language,
                    transcript=user_text[:100],
                )
                assistant_text = LANGUAGE_CONFIRMATIONS[active_language]
            else:
                active_language = "en"
                assistant_text = LANGUAGE_RETRY_MESSAGES["en"]
                logger.info(
                    "call.language.unresolved",
                    session_id=session_id,
                    transcript=user_text[:100],
                )

            user_turn = CallTurn(
                turn_id=turn_id,
                session_id=session_id,
                role="user",
                text=user_text,
                audio_path=user_audio_path,
                detected_language=detected_language,
                created_at=datetime.utcnow(),
            )
            session_ref.collection("turns").document(turn_id).set(
                user_turn.model_dump(mode="json")
            )
            assistant_turn = await self._persist_assistant_turn(
                bucket=bucket,
                client=client,
                session_ref=session_ref,
                user_id=user_id,
                session_id=session_id,
                turn_id=turn_id,
                user_text=user_text,
                assistant_text=assistant_text,
                language=active_language,
                start_time=start_time,
            )
            await client.close()
            return assistant_turn

        # Keep the configured voice layer stable after language selection.
        if active_language != session_language:
            active_language = session_language

        # Persist user turn
        user_turn = CallTurn(
            turn_id=turn_id,
            session_id=session_id,
            role="user",
            text=user_text,
            audio_path=user_audio_path,
            detected_language=active_language,
            created_at=datetime.utcnow(),
        )
        session_ref.collection("turns").document(turn_id).set(
            user_turn.model_dump(mode="json")
        )

        # 4. Fetch document context
        doc_context = ""
        if doc_id:
            doc_context = await self._fetch_document_context(user_id, doc_id)

        if not doc_context:
            assistant_text = NO_DOCUMENT_MESSAGES.get(active_language, NO_DOCUMENT_MESSAGES["en"])
            logger.warning("call.document_context.missing", session_id=session_id, doc_id=doc_id)
        else:
            # 5. Fetch recent chat history
            history = await self._get_recent_turns(session_ref, limit=4)

            # 6. Build LLM prompt using detected language
            messages = self._build_lawyer_messages(
                language=active_language,
                doc_context=doc_context,
                history=history,
                user_query=user_text,
            )

            # 7. LLM
            try:
                assistant_text = await client.chat_completion_text(
                    messages=messages,
                    max_tokens=1024,
                    temperature=0.3,
                )
                assistant_text = self._clean_voice_answer(assistant_text, active_language)
            except Exception as e:
                logger.error("call.llm.failed", session_id=session_id, error=str(e))
                assistant_text = GUARDRAILS.get(active_language, GUARDRAILS["en"])

        assistant_turn = await self._persist_assistant_turn(
            bucket=bucket,
            client=client,
            session_ref=session_ref,
            user_id=user_id,
            session_id=session_id,
            turn_id=turn_id,
            user_text=user_text,
            assistant_text=assistant_text,
            language=active_language,
            start_time=start_time,
        )

        logger.info(
            "call.turn.complete",
            session_id=session_id,
            latency_ms=assistant_turn.latency_ms,
            detected_language=active_language,
            user_text=user_text[:60],
            ai_text=assistant_text[:60],
        )

        await client.close()
        return assistant_turn

    # ------------------------------------------------------------------
    # Voice Helpers
    # ------------------------------------------------------------------

    async def _persist_assistant_turn(
        self,
        bucket: Any,
        client: SarvamClient,
        session_ref: Any,
        user_id: str,
        session_id: str,
        turn_id: str,
        user_text: str,
        assistant_text: str,
        language: str,
        start_time: float,
    ) -> CallTurn:
        """Generate assistant speech, upload it, and persist the assistant turn."""
        ai_audio_path = f"calls/{user_id}/{session_id}/assistant_{turn_id}.mp3"
        audio_url = None
        try:
            audio_bytes_out = await client.synthesize_speech(
                text=assistant_text,
                language=language,
                output_audio_codec="mp3",
            )
            ai_blob = bucket.blob(ai_audio_path)
            await asyncio.to_thread(
                ai_blob.upload_from_string,
                audio_bytes_out,
                content_type="audio/mpeg",
            )
            audio_url = ai_blob.generate_signed_url(
                version="v4",
                expiration=timedelta(days=7),
                method="GET",
            )
        except Exception as e:
            logger.error("call.tts.failed", session_id=session_id, error=str(e))

        assistant_turn = CallTurn(
            turn_id=f"{turn_id}_ai",
            session_id=session_id,
            role="assistant",
            text=assistant_text,
            audio_path=ai_audio_path if audio_url else None,
            audio_url=audio_url,
            latency_ms=int((time.time() - start_time) * 1000),
            detected_language=language,
            user_text=user_text,
            created_at=datetime.utcnow(),
        )
        session_ref.collection("turns").document(assistant_turn.turn_id).set(
            assistant_turn.model_dump(mode="json")
        )
        return assistant_turn

    @staticmethod
    def _extract_requested_language(text: str) -> Optional[str]:
        """Find a supported language name in the user's first spoken turn."""
        if not text:
            return None

        normalized = text.casefold()
        for language, aliases in LANGUAGE_ALIASES.items():
            for alias in aliases:
                alias_normalized = alias.casefold()
                if alias_normalized.isascii():
                    if re.search(rf"\b{re.escape(alias_normalized)}\b", normalized):
                        return language
                elif alias_normalized in normalized:
                    return language
        return None

    @staticmethod
    def _normalize_audio_content_type(content_type: str) -> str:
        mime_type = (content_type or "audio/webm").split(";")[0].strip().lower()
        return mime_type if mime_type.startswith("audio/") else "audio/webm"

    @staticmethod
    def _audio_extension(content_type: str) -> str:
        return {
            "audio/webm": "webm",
            "audio/mp4": "mp4",
            "audio/mpeg": "mp3",
            "audio/mp3": "mp3",
            "audio/wav": "wav",
            "audio/x-wav": "wav",
            "audio/ogg": "ogg",
            "audio/aac": "aac",
            "audio/flac": "flac",
        }.get(content_type, "webm")

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _resolve_latest_document_id(self, user_id: str) -> Optional[str]:
        """Return the user's most recent document id for generic call entrypoints."""
        try:
            db = get_firestore()
            docs = (
                db.collection("users")
                .document(user_id)
                .collection("documents")
                .order_by("uploaded_at", direction=firestore.Query.DESCENDING)
                .limit(1)
                .stream()
            )
            for doc in docs:
                return doc.id
        except Exception as e:
            logger.warning("call.latest_doc_lookup.failed", user_id=user_id, error=str(e))
        return None

    def _clean_voice_answer(self, text: str, language: str) -> str:
        """Strip model scratchpad leakage before the answer reaches UI or TTS."""
        fallback = UNCLEAN_RESPONSE_FALLBACKS.get(language, UNCLEAN_RESPONSE_FALLBACKS["en"])
        cleaned = (text or "").strip()
        if not cleaned:
            return fallback

        cleaned = re.sub(r"<think>.*?</think>", "", cleaned, flags=re.IGNORECASE | re.DOTALL).strip()
        final_match = re.search(
            r"(?:final answer|answer)\s*[:\-]\s*(.+)",
            cleaned,
            flags=re.IGNORECASE | re.DOTALL,
        )
        if final_match:
            cleaned = final_match.group(1).strip()

        lowered = cleaned.casefold()
        if any(marker.casefold() in lowered for marker in REASONING_MARKERS):
            logger.warning("call.llm.reasoning_leak.blocked", language=language)
            return fallback

        cleaned = re.sub(r"\*\*(.*?)\*\*", r"\1", cleaned)
        cleaned = re.sub(r"^#{1,6}\s*", "", cleaned, flags=re.MULTILINE)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
        return cleaned or fallback

    async def _fetch_document_context(self, user_id: str, doc_id: str) -> str:
        """Fetch document text from Firestore or Storage."""
        db = get_firestore()
        doc_ref = (
            db.collection("users")
            .document(user_id)
            .collection("documents")
            .document(doc_id)
        )
        doc = doc_ref.get()
        if not doc.exists:
            return ""

        data = doc.to_dict()

        # Try to get parsed markdown from Firestore directly
        parsed_markdown = data.get("parsed_markdown", "")
        if parsed_markdown:
            return self._truncate_context(parsed_markdown)

        # Fallback: download original file from Storage and parse on-demand
        file_path = data.get("file_path", "")
        if not file_path:
            return ""

        try:
            bucket = get_storage_bucket()
            blob = bucket.blob(file_path)
            content = await asyncio.to_thread(blob.download_as_bytes)

            suffix = Path(file_path).suffix.lower()
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(content)
                tmp_path = Path(tmp.name)

            try:
                parser = DocumentParser()
                result = await parser.parse(tmp_path)
                return self._truncate_context(result.get("markdown", ""))
            finally:
                if tmp_path.exists():
                    os.remove(tmp_path)
        except Exception as e:
            logger.warning("call.doc_fetch.failed", doc_id=doc_id, error=str(e))
            return ""

    def _truncate_context(self, text: str) -> str:
        """Truncate document text to fit within LLM token budget."""
        if len(text) <= self.max_doc_chars:
            return text
        return text[: self.max_doc_chars] + "\n\n[Document truncated due to length]"

    async def _get_recent_turns(
        self, session_ref: Any, limit: int = 4
    ) -> list[dict[str, str]]:
        """Fetch recent turns for chat history."""
        turns_ref = (
            session_ref.collection("turns")
            .order_by("created_at", direction=firestore.Query.DESCENDING)
            .limit(limit)
            .stream()
        )
        turns = []
        for t in turns_ref:
            d = t.to_dict()
            turns.append({
                "role": d.get("role", "user"),
                "text": d.get("text", ""),
            })
        # Reverse to chronological order
        turns.reverse()
        return turns

    def _build_lawyer_messages(
        self,
        language: str,
        doc_context: str,
        history: list[dict[str, str]],
        user_query: str,
    ) -> list[dict[str, str]]:
        """Build message list for the lawyer LLM."""
        guardrail = GUARDRAILS.get(language, GUARDRAILS["en"])
        language_name = LANGUAGE_DISPLAY_NAMES.get(language, "English")

        system_content = LAWYER_PROMPT.format(
            language=f"{language_name} ({LANGUAGE_CODES.get(language, 'en-IN')})",
            guardrail=guardrail,
            doc_context=doc_context or "No document provided.",
        )

        messages: list[dict[str, str]] = [
            {"role": "system", "content": system_content},
        ]

        for h in history:
            role = h["role"]
            text = h["text"]
            messages.append({"role": role, "content": text})

        messages.append({"role": "user", "content": user_query})
        return messages
