"""Sarvam AI client wrapper for chat and document intelligence."""

import asyncio
import json
import tempfile
import zipfile
from pathlib import Path
from typing import Any, AsyncGenerator, Optional

import httpx
import structlog
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from src.config import get_settings

logger = structlog.get_logger()


class SarvamError(Exception):
    """Custom exception for Sarvam API errors."""

    pass


class SarvamClient:
    """Unified client for Sarvam AI APIs.

    Uses raw HTTP for Chat (OpenAI-compatible) and the official
    ``sarvamai`` SDK for Document Intelligence.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.api_key = self.settings.sarvam_api_key
        self.chat_url = self.settings.sarvam_chat_url
        self.timeout = self.settings.sarvam_timeout
        self._chat_client: Optional[httpx.AsyncClient] = None
        self._sdk_client: Optional[Any] = None
        self._async_sdk_client: Optional[Any] = None

    async def _get_chat_client(self) -> httpx.AsyncClient:
        if self._chat_client is None:
            self._chat_client = httpx.AsyncClient(
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                timeout=self.timeout,
            )
        return self._chat_client

    def _get_sdk_client(self) -> Any:
        """Lazy-load the official Sarvam SDK client (sync)."""
        if self._sdk_client is None:
            try:
                from sarvamai import SarvamAI

                self._sdk_client = SarvamAI(api_subscription_key=self.api_key)
            except Exception as exc:
                raise SarvamError(f"Failed to initialise Sarvam SDK: {exc}") from exc
        return self._sdk_client

    def _get_async_sdk_client(self) -> Any:
        """Lazy-load the official Sarvam SDK client (async)."""
        if self._async_sdk_client is None:
            try:
                from sarvamai import AsyncSarvamAI

                self._async_sdk_client = AsyncSarvamAI(api_subscription_key=self.api_key)
            except Exception as exc:
                raise SarvamError(f"Failed to initialise Async Sarvam SDK: {exc}") from exc
        return self._async_sdk_client

    @retry(
        retry=retry_if_exception_type((httpx.HTTPStatusError, httpx.NetworkError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    async def chat_completion(
        self,
        messages: list[dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False,
    ) -> dict[str, Any]:
        """Call Sarvam chat completion API."""
        if not self.api_key:
            raise SarvamError("SARVAM_API_KEY is not set")

        client = await self._get_chat_client()
        payload = {
            "model": model or self.settings.sarvam_chat_model,
            "messages": messages,
            "temperature": temperature if temperature is not None else self.settings.agent_temperature,
            "max_tokens": max_tokens if max_tokens is not None else self.settings.agent_max_tokens,
            "stream": stream,
        }

        logger.info("sarvam.chat.request", model=payload["model"], message_count=len(messages))
        try:
            response = await client.post(self.chat_url, json=payload)
            response.raise_for_status()
        except httpx.HTTPStatusError as e:
            logger.error(
                "sarvam.chat.http_error",
                status=e.response.status_code,
                body=e.response.text[:1000],
                payload_size=len(str(payload)),
            )
            raise
        data = response.json()
        logger.info("sarvam.chat.response", tokens_used=data.get("usage", {}).get("total_tokens", 0))
        return data

    def _extract_content(self, data: dict[str, Any]) -> str:
        """Robustly extract assistant content from chat response.

        Sarvam 105B may return text in ``reasoning_content`` rather than
        ``content`` depending on the model mode.
        """
        try:
            choices = data.get("choices", [])
            if not choices:
                raise SarvamError("No choices in response")
            choice = choices[0]
            message = choice.get("message") or choice.get("delta") or {}
            # Sarvam 105B sometimes puts output in reasoning_content
            text = message.get("content") or message.get("reasoning_content") or ""
            return str(text)
        except Exception as exc:
            logger.error("sarvam.chat.parse_error", response=data, error=str(exc))
            raise SarvamError(f"Failed to parse chat response: {exc}") from exc

    async def chat_completion_text(
        self,
        messages: list[dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """Convenience wrapper that returns just the text content."""
        data = await self.chat_completion(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=False,
        )
        return self._extract_content(data)

    async def chat_completion_stream(
        self,
        messages: list[dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> AsyncGenerator[str, None]:
        """Stream Sarvam chat completion tokens."""
        client = await self._get_chat_client()
        payload = {
            "model": model or self.settings.sarvam_chat_model,
            "messages": messages,
            "temperature": temperature if temperature is not None else self.settings.agent_temperature,
            "max_tokens": max_tokens if max_tokens is not None else self.settings.agent_max_tokens,
            "stream": True,
        }

        async with client.stream("POST", self.chat_url, json=payload) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    chunk = line[6:]
                    if chunk == "[DONE]":
                        break
                    try:
                        parsed = json.loads(chunk)
                        delta = parsed.get("choices", [{}])[0].get("delta", {}).get("content", "")
                        if delta:
                            yield delta
                    except json.JSONDecodeError:
                        continue

    # ------------------------------------------------------------------
    # Document Intelligence (via official SDK)
    # ------------------------------------------------------------------

    def parse_document_sync(
        self,
        file_path: Path,
        language: str = "en-IN",
        output_format: str = "md",
    ) -> dict[str, Any]:
        """Parse a document using Sarvam Vision (synchronous SDK call).

        Returns dict with ``markdown`` and ``structured_data`` keys.
        """
        if not self.api_key:
            raise SarvamError("SARVAM_API_KEY is not set")

        sdk = self._get_sdk_client()
        logger.info("sarvam.vision.start", file=file_path.name, language=language)

        job = sdk.document_intelligence.create_job(
            language=language,
            output_format=output_format,
        )
        logger.info("sarvam.vision.job_created", job_id=job.job_id)

        job.upload_file(str(file_path))
        logger.info("sarvam.vision.file_uploaded", job_id=job.job_id)

        job.start()
        logger.info("sarvam.vision.job_started", job_id=job.job_id)

        status = job.wait_until_complete()
        logger.info(
            "sarvam.vision.job_completed",
            job_id=job.job_id,
            state=status.job_state,
        )

        if status.job_state not in ("Completed", "PartiallyCompleted"):
            raise SarvamError(f"Document job failed: {status.job_state}")

        with tempfile.TemporaryDirectory() as tmpdir:
            zip_path = Path(tmpdir) / "output.zip"
            job.download_output(str(zip_path))

            extract_dir = Path(tmpdir) / "extracted"
            extract_dir.mkdir()
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(extract_dir)

            # Read JSON page data (always included)
            json_files = list(extract_dir.glob("*.json"))
            structured_data: Any = {}
            if json_files:
                with open(json_files[0], "r", encoding="utf-8") as f:
                    structured_data = json.load(f)

            # Read markdown if available
            md_files = list(extract_dir.glob("*.md"))
            md_text = ""
            if md_files:
                md_text = md_files[0].read_text(encoding="utf-8")

            return {
                "job_id": job.job_id,
                "status": status,
                "structured_data": structured_data,
                "markdown": md_text,
            }

    async def parse_document(
        self,
        file_path: Path,
        language: str = "en-IN",
        output_format: str = "md",
    ) -> dict[str, Any]:
        """Async wrapper around ``parse_document_sync`` (runs in thread pool)."""
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(
            None,
            self.parse_document_sync,
            file_path,
            language,
            output_format,
        )

    # ------------------------------------------------------------------
    # Speech-to-Text (via official async SDK — saaras:v3)
    # ------------------------------------------------------------------

    async def transcribe_audio(
        self,
        audio_bytes: bytes,
        language: str = "en",
        model: str = "saaras:v3",
        mode: str = "transcribe",
        content_type: str = "audio/webm",
    ) -> dict[str, str]:
        """Transcribe audio bytes to text using Sarvam STT.

        Args:
            audio_bytes: Raw audio file bytes (webm/mp3/wav).
            language: Short language code (en, hi, ta, te, bn) or "auto" for auto-detect.
            model: STT model to use (default saaras:v3).
            mode: Transcription mode for saaras:v3
                  (transcribe, translate, verbatim, translit, codemix).
            content_type: Browser-recorded audio MIME type.

        Returns:
            dict with "transcript" and "language" keys.
        """
        if not self.api_key:
            raise SarvamError("SARVAM_API_KEY is not set")

        sdk = self._get_async_sdk_client()

        # Map short code to BCP-47
        lang_map = {
            "en": "en-IN",
            "hi": "hi-IN",
            "ta": "ta-IN",
            "te": "te-IN",
            "bn": "bn-IN",
        }
        language_code = lang_map.get(language, "en-IN")

        # Prepare file tuple for SDK: (filename, content, content_type)
        mime_type = content_type.split(";")[0].strip().lower() or "audio/webm"
        ext_map = {
            "audio/webm": "webm",
            "audio/mp4": "mp4",
            "audio/mpeg": "mp3",
            "audio/mp3": "mp3",
            "audio/wav": "wav",
            "audio/x-wav": "wav",
            "audio/ogg": "ogg",
            "audio/aac": "aac",
            "audio/flac": "flac",
        }
        file_tuple = (f"audio.{ext_map.get(mime_type, 'webm')}", audio_bytes, mime_type)

        logger.info(
            "sarvam.stt.request",
            language=language_code if language != "auto" else "auto",
            model=model,
            mode=mode,
            content_type=mime_type,
            bytes=len(audio_bytes),
        )

        try:
            kwargs = {
                "file": file_tuple,
                "model": model,
                "mode": mode,
            }
            if language != "auto":
                kwargs["language_code"] = language_code
            response = await sdk.speech_to_text.transcribe(**kwargs)
        except Exception as exc:
            logger.error("sarvam.stt.error", error=str(exc))
            raise SarvamError(f"STT transcription failed: {exc}") from exc

        # Extract transcript text
        transcript = ""
        response_language_code = ""
        if hasattr(response, "transcript"):
            transcript = response.transcript
            response_language_code = getattr(response, "language_code", "") or ""
        elif hasattr(response, "text"):
            transcript = response.text
            response_language_code = getattr(response, "language_code", "") or ""
        elif isinstance(response, dict):
            transcript = response.get("transcript", "")
            response_language_code = response.get("language_code", "") or ""

        # Detect language from response or transcript
        detected_language = self._language_code_to_short(response_language_code) or self._detect_language(
            str(transcript)
        )

        logger.info(
            "sarvam.stt.response",
            transcript=transcript[:100],
            language_code=response_language_code,
            detected_language=detected_language,
        )
        return {"transcript": str(transcript), "language": detected_language}

    @staticmethod
    def _language_code_to_short(language_code: str) -> str:
        """Convert Sarvam BCP-47 language codes to app short codes."""
        normalized = language_code.strip()
        if "-" in normalized:
            normalized = f"{normalized[:2].lower()}-{normalized[-2:].upper()}"
        bcp_map = {
            "en-IN": "en",
            "hi-IN": "hi",
            "ta-IN": "ta",
            "te-IN": "te",
            "bn-IN": "bn",
        }
        return bcp_map.get(normalized, "")

    @staticmethod
    def _detect_language(text: str) -> str:
        """Detect language from text using Unicode script ranges."""
        if not text:
            return "en"

        # Count characters by script
        hindi_count = sum(1 for c in text if "\u0900" <= c <= "\u097F")
        tamil_count = sum(1 for c in text if "\u0B80" <= c <= "\u0BFF")
        telugu_count = sum(1 for c in text if "\u0C00" <= c <= "\u0C7F")
        bengali_count = sum(1 for c in text if "\u0980" <= c <= "\u09FF")

        counts = {
            "hi": hindi_count,
            "ta": tamil_count,
            "te": telugu_count,
            "bn": bengali_count,
        }

        best = max(counts, key=counts.get)
        if counts[best] > 0:
            return best
        return "en"

    # ------------------------------------------------------------------
    # Text-to-Speech (via official async SDK — bulbul:v3)
    # ------------------------------------------------------------------

    async def synthesize_speech(
        self,
        text: str,
        language: str = "en",
        speaker: Optional[str] = None,
        model: str = "bulbul:v3",
        pace: float = 1.0,
        output_audio_codec: str = "mp3",
    ) -> bytes:
        """Synthesize speech from text using Sarvam TTS.

        Args:
            text: Text to convert to speech (max 2500 chars for bulbul:v3).
            language: Short language code (en, hi, ta, te, bn).
            speaker: Voice speaker. Defaults per language if not provided.
            model: TTS model (default bulbul:v3).
            pace: Speech speed (0.5–2.0 for bulbul:v3).
            output_audio_codec: Sarvam output codec. Defaults to mp3 for browser playback.

        Returns:
            Raw MP3 audio bytes.
        """
        if not self.api_key:
            raise SarvamError("SARVAM_API_KEY is not set")

        sdk = self._get_async_sdk_client()

        # Map short code to BCP-47
        lang_map = {
            "en": "en-IN",
            "hi": "hi-IN",
            "ta": "ta-IN",
            "te": "te-IN",
            "bn": "bn-IN",
        }
        target_language_code = lang_map.get(language, "en-IN")

        # Default speakers per language (bulbul:v3)
        default_speakers = {
            "en": "shubh",
            "hi": "neha",
            "ta": "kavya",
            "te": "priya",
            "bn": "ritu",
        }
        chosen_speaker = speaker or default_speakers.get(language, "shubh")

        # Truncate if needed (bulbul:v3 max 2500 chars)
        if len(text) > 2500:
            text = text[:2497] + "..."

        logger.info(
            "sarvam.tts.request",
            language=target_language_code,
            speaker=chosen_speaker,
            model=model,
            output_audio_codec=output_audio_codec,
            text_len=len(text),
        )

        try:
            response = await sdk.text_to_speech.convert(
                text=text,
                target_language_code=target_language_code,
                speaker=chosen_speaker,
                model=model,
                pace=pace,
                output_audio_codec=output_audio_codec,
            )
        except Exception as exc:
            logger.error("sarvam.tts.error", error=str(exc))
            raise SarvamError(f"TTS synthesis failed: {exc}") from exc

        # Extract audio bytes from base64-encoded response
        import base64

        audio_bytes = b""
        if hasattr(response, "audios") and response.audios:
            # Sarvam TTS returns list of base64 strings in .audios
            audio_bytes = base64.b64decode(response.audios[0])
        elif hasattr(response, "audio"):
            audio_bytes = base64.b64decode(response.audio)
        elif hasattr(response, "audio_data"):
            audio_bytes = base64.b64decode(response.audio_data)
        elif isinstance(response, dict):
            audio_b64 = response.get("audio") or response.get("audio_data", "")
            if audio_b64:
                audio_bytes = base64.b64decode(audio_b64)

        logger.info("sarvam.tts.response", audio_bytes=len(audio_bytes))
        return audio_bytes

    async def close(self) -> None:
        """Close HTTP clients."""
        if self._chat_client:
            await self._chat_client.aclose()
            self._chat_client = None
