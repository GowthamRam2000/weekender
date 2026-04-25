"""Base agent class and specialist implementations."""

import asyncio
import json
import time
from typing import Any

import structlog

from src.config import get_settings
from src.i18n.prompts import get_system_prompt
from src.models import AgentOutput, Finding, RiskRating
from src.utils.sarvam_client import SarvamClient

logger = structlog.get_logger()


class BaseAgent:
    """Base class for all legal specialist agents."""

    def __init__(self, agent_id: str, agent_name: str) -> None:
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.settings = get_settings()

    async def analyze(
        self,
        clauses: list[Any],
        language: str = "en",
        jurisdiction: str = "",
    ) -> AgentOutput:
        """Analyze clauses and return structured output."""
        start_time = time.time()
        client = SarvamClient()

        system_prompt = get_system_prompt(self.agent_id, language)

        # Build user prompt with clauses
        clauses_text = self._format_clauses(clauses)
        user_prompt = f"""JURISDICTION: {jurisdiction or "Not specified"}

CLAUSES TO REVIEW:
{clauses_text}

Analyze each clause. Return ONLY valid JSON matching the specified format.
Keep responses concise to fit within token limits. Use brief rationales (1-2 sentences max).
"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        logger.info(
            f"agent.{self.agent_id}.start",
            clauses=len(clauses),
            language=language,
        )

        try:
            text = await client.chat_completion_text(
                messages=messages,
                max_tokens=self.settings.agent_max_tokens,
                temperature=self.settings.agent_temperature,
            )

            # Parse JSON from response
            findings, overall = self._parse_response(text)

            latency_ms = int((time.time() - start_time) * 1000)

            # Estimate cost (very rough: ~$0.50/1M tokens for Sarvam 105B)
            tokens_used = len(text.split()) * 2  # rough estimate
            cost_usd = tokens_used * 0.0000005

            logger.info(
                f"agent.{self.agent_id}.complete",
                findings=len(findings),
                latency_ms=latency_ms,
            )

            return AgentOutput(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                findings=findings,
                overall_assessment=overall,
                confidence=self._avg_confidence(findings),
                tokens_used=tokens_used,
                cost_usd=cost_usd,
                latency_ms=latency_ms,
            )

        except Exception as e:
            logger.error(f"agent.{self.agent_id}.error", error=str(e))
            return AgentOutput(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                overall_assessment=f"Error during analysis: {e}",
                confidence=0.0,
            )
        finally:
            await client.close()

    @staticmethod
    def _sanitize_text(text: str) -> str:
        """Remove control characters that break JSON serialization."""
        return "".join(
            ch for ch in text if ch == "\n" or ch == "\r" or ch == "\t" or ord(ch) >= 32
        )

    def _format_clauses(self, clauses: list[Any]) -> str:
        """Format clauses for the prompt."""
        lines = []
        for c in clauses:
            heading = f"[{c.heading}]" if c.heading else ""
            ctype = f"({c.clause_type})" if c.clause_type else ""
            lines.append(f"\n--- CLAUSE {c.id} {heading} {ctype} ---\n{c.text[:800]}")
        return "\n".join(lines)

    def _parse_response(self, text: str) -> tuple[list[Finding], str]:
        """Parse agent response text into findings."""
        findings: list[Finding] = []
        overall = ""

        # Try to extract JSON from response
        json_text = self._extract_json(text)
        if json_text:
            try:
                data = json.loads(json_text)
                overall = self._sanitize_text(data.get("overall_assessment", ""))
                for f in data.get("findings", []):
                    findings.append(
                        Finding(
                            clause_id=f.get("clause_id", ""),
                            original_text=self._sanitize_text(f.get("original_text", "")),
                            proposed_text=self._sanitize_text(f.get("proposed_text", "")),
                            rationale=self._sanitize_text(f.get("rationale", "")),
                            risk_rating=RiskRating(f.get("risk_rating", "ok")),
                            confidence=f.get("confidence", 0.5),
                        )
                    )
            except (json.JSONDecodeError, ValueError) as e:
                logger.warning(f"agent.{self.agent_id}.json_parse_failed", error=str(e))
                overall = self._sanitize_text(text[:500])
        else:
            overall = self._sanitize_text(text[:500])

        return findings, overall

    def _extract_json(self, text: str) -> str:
        """Extract JSON block from text."""
        # Look for JSON between triple backticks
        if "```json" in text:
            start = text.find("```json") + 7
            end = text.find("```", start)
            raw = text[start:end].strip()
            return self._clean_json_string(raw)
        if "```" in text:
            start = text.find("```") + 3
            end = text.find("```", start)
            raw = text[start:end].strip()
            return self._clean_json_string(raw)
        # Look for JSON between curly braces
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return self._clean_json_string(text[start : end + 1])
        return ""

    def _clean_json_string(self, raw: str) -> str:
        """Fix common LLM JSON errors: raw newlines/tabs inside string values."""
        import re
        # Replace raw newlines and tabs inside JSON with escaped versions
        # We need to be careful to only do this inside string values, not between keys
        result = []
        in_string = False
        escape_next = False
        for ch in raw:
            if escape_next:
                result.append(ch)
                escape_next = False
                continue
            if ch == "\\":
                result.append(ch)
                escape_next = True
                continue
            if ch == '"':
                in_string = not in_string
                result.append(ch)
                continue
            if in_string and ch == "\n":
                result.append("\\n")
                continue
            if in_string and ch == "\t":
                result.append("\\t")
                continue
            if in_string and ord(ch) < 32:
                # Strip other control characters inside strings
                continue
            result.append(ch)
        return "".join(result)

    def _avg_confidence(self, findings: list[Finding]) -> float:
        if not findings:
            return 0.0
        return sum(f.confidence for f in findings) / len(findings)
