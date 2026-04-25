"""Reconciliation engine: merge agent outputs, detect disagreements."""

from collections import defaultdict
from typing import Any

import structlog

from src.models import AgentOutput, Disagreement, Finding, Redline, RiskRating, RiskSummary
from src.i18n.prompts import get_guardrail

logger = structlog.get_logger()

RISK_ORDER = [RiskRating.CRITICAL, RiskRating.HIGH, RiskRating.MEDIUM, RiskRating.LOW, RiskRating.OK]


class ReconciliationEngine:
    """Merge findings from multiple agents, detect disagreements, produce redlines."""

    def __init__(self) -> None:
        pass

    def reconcile(
        self,
        agent_outputs: dict[str, AgentOutput],
        language: str = "en",
    ) -> tuple[list[Redline], list[Disagreement], RiskSummary]:
        """Reconcile all agent outputs into redlines.

        Returns:
            redlines: merged list of redline changes
            disagreements: list of disagreements between agents
            risk_summary: aggregated risk counts
        """
        logger.info("reconcile.start", agents=len(agent_outputs))

        # Group findings by clause_id
        by_clause: dict[str, list[Finding]] = defaultdict(list)
        for agent_id, output in agent_outputs.items():
            for finding in output.findings:
                by_clause[finding.clause_id].append(finding)

        redlines: list[Redline] = []
        disagreements: list[Disagreement] = []
        risk_counts = {r: 0 for r in RiskRating}

        for clause_id, findings in by_clause.items():
            if len(findings) == 1:
                # Single agent reviewed this clause
                f = findings[0]
                redlines.append(self._finding_to_redline(f, language))
                risk_counts[f.risk_rating] += 1
            else:
                # Multiple agents reviewed — check for disagreements
                merged, has_disagreement = self._merge_findings(clause_id, findings)
                redlines.append(merged)
                risk_counts[merged.risk_rating] += 1

                if has_disagreement:
                    disagreements.append(
                        self._create_disagreement(clause_id, findings)
                    )

        # Sort redlines by risk severity
        redlines.sort(key=lambda r: RISK_ORDER.index(r.risk_rating))

        summary = RiskSummary(
            critical_count=risk_counts[RiskRating.CRITICAL],
            high_count=risk_counts[RiskRating.HIGH],
            medium_count=risk_counts[RiskRating.MEDIUM],
            low_count=risk_counts[RiskRating.LOW],
            ok_count=risk_counts[RiskRating.OK],
            overall_assessment=self._generate_overall(redlines),
        )

        logger.info(
            "reconcile.complete",
            redlines=len(redlines),
            disagreements=len(disagreements),
        )
        return redlines, disagreements, summary

    def _finding_to_redline(self, finding: Finding, language: str) -> Redline:
        """Convert a single finding to a redline."""
        return Redline(
            clause_id=finding.clause_id,
            change_type="modify" if finding.proposed_text else "flag",
            original=finding.original_text,
            proposed=finding.proposed_text or finding.original_text,
            rationale=finding.rationale,
            risk_rating=finding.risk_rating,
            citations=finding.citations,
            warning_banner=get_guardrail(language),
            agents_involved=[finding.clause_id],  # simplified
        )

    def _merge_findings(
        self, clause_id: str, findings: list[Finding]
    ) -> tuple[Redline, bool]:
        """Merge multiple findings on the same clause.

        Uses highest risk rating. Surfaces disagreement if risk ratings differ.
        """
        # Use finding with highest risk
        sorted_findings = sorted(
            findings, key=lambda f: RISK_ORDER.index(f.risk_rating)
        )
        primary = sorted_findings[0]

        # Check for meaningful disagreement
        risk_ratings = {f.risk_rating for f in findings}
        has_disagreement = len(risk_ratings) > 1

        # Combine rationales
        rationales = []
        agents_involved = []
        for f in findings:
            rationales.append(f"[{f.risk_rating.value}] {f.rationale}")
            agents_involved.append(f.clause_id)

        merged_rationale = " | ".join(rationales)

        return Redline(
            clause_id=clause_id,
            change_type="modify" if primary.proposed_text else "flag",
            original=primary.original_text,
            proposed=primary.proposed_text or primary.original_text,
            rationale=merged_rationale,
            risk_rating=primary.risk_rating,
            citations=primary.citations,
            warning_banner=primary.risk_rating.value,
            agents_involved=list(set(agents_involved)),
        ), has_disagreement

    def _create_disagreement(self, clause_id: str, findings: list[Finding]) -> Disagreement:
        """Create a Disagreement record when agents conflict."""
        from src.models import AgentOpinion

        opinions = []
        for f in findings:
            opinions.append(
                AgentOpinion(
                    agent_id=f.clause_id,  # should be agent_id, simplified
                    risk_rating=f.risk_rating,
                    rationale=f.rationale,
                    confidence=f.confidence,
                    citations=f.citations,
                )
            )

        return Disagreement(
            clause_id=clause_id,
            opinions=opinions,
            gc_override=None,
            clause_text=findings[0].original_text[:200],
        )

    def _generate_overall(self, redlines: list[Redline]) -> str:
        """Generate overall risk assessment text."""
        critical = sum(1 for r in redlines if r.risk_rating == RiskRating.CRITICAL)
        high = sum(1 for r in redlines if r.risk_rating == RiskRating.HIGH)

        if critical > 0:
            return f"Contract has {critical} critical issue(s) requiring immediate attention and {high} high-risk item(s)."
        elif high > 0:
            return f"Contract has {high} high-risk item(s) that should be negotiated before signing."
        else:
            return "Contract appears broadly acceptable with minor issues noted."
