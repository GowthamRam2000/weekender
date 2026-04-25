"""Quick integration test for Phase 2 pipeline."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from src.parsers.chunker import ClauseChunker
from src.agents.redline_synth import ReconciliationEngine
from src.generators.redline_pdf import RedlinePDFGenerator
from src.models import Redline, RiskRating, AgentOutput, Finding


async def test_chunker():
    """Test clause chunking."""
    print("\n📄 Testing Clause Chunker...")
    sample = """
# 1. Definitions
"Affiliate" means any entity that controls, is controlled by, or is under common control.

# 2. Term and Renewal
This Agreement shall commence on the Effective Date and continue for one year.
The Agreement will automatically renew for successive one-year periods.

# 3. Limitation of Liability
Company's total liability shall not exceed the total amount paid by Customer.

# 4. Intellectual Property
All work product shall be deemed work made for hire.
"""
    chunker = ClauseChunker()
    clauses = chunker.chunk(sample)
    print(f"   ✅ Chunked into {len(clauses)} clauses")
    for c in clauses:
        print(f"      {c.id}: {c.heading or 'NO HEADING'} ({c.clause_type or 'unknown'})")
    return clauses


async def test_pdf_generator():
    """Test PDF generation."""
    print("\n📄 Testing PDF Generator...")
    generator = RedlinePDFGenerator()
    redlines = [
        Redline(
            clause_id="c001",
            change_type="modify",
            original="Company's liability is unlimited.",
            proposed="Company's liability is capped at fees paid in 12 months.",
            rationale="Uncapped liability is a critical risk for SaaS vendors.",
            risk_rating=RiskRating.CRITICAL,
            agents_involved=["corporate"],
        ),
        Redline(
            clause_id="c002",
            change_type="modify",
            original="All IP belongs to Company.",
            proposed="Customer retains ownership of pre-existing IP.",
            rationale="Ambiguous work-for-hire language may not cover all deliverables.",
            risk_rating=RiskRating.HIGH,
            agents_involved=["ip"],
        ),
    ]
    path = generator.generate(redlines, "test-saas.pdf", language="en")
    print(f"   ✅ PDF generated: {path}")
    print(f"   ✅ File size: {path.stat().st_size} bytes")
    return path


async def test_reconciliation():
    """Test reconciliation with disagreement."""
    print("\n📄 Testing Reconciliation Engine...")
    engine = ReconciliationEngine()

    # Simulate conflicting outputs
    outputs = {
        "corporate": AgentOutput(
            agent_id="corporate",
            agent_name="Corporate",
            findings=[
                Finding(
                    clause_id="c001",
                    original_text="Liability cap is $1M",
                    proposed_text="Liability cap is $500K",
                    rationale="Too high for a startup",
                    risk_rating=RiskRating.HIGH,
                    confidence=0.85,
                )
            ],
            confidence=0.85,
        ),
        "ip": AgentOutput(
            agent_id="ip",
            agent_name="IP",
            findings=[
                Finding(
                    clause_id="c001",
                    original_text="Liability cap is $1M",
                    proposed_text="Liability cap is $2M",
                    rationale="$1M is reasonable for IP exposure",
                    risk_rating=RiskRating.MEDIUM,
                    confidence=0.75,
                )
            ],
            confidence=0.75,
        ),
    }

    redlines, disagreements, summary = engine.reconcile(outputs, language="en")
    print(f"   ✅ Redlines: {len(redlines)}")
    print(f"   ✅ Disagreements: {len(disagreements)}")
    print(f"   ✅ Summary: {summary.overall_assessment}")
    return redlines, disagreements, summary


async def main():
    print("=" * 60)
    print("  40AI Legal Team — Phase 2 Integration Tests")
    print("=" * 60)

    await test_chunker()
    await test_reconciliation()
    await test_pdf_generator()

    print("\n" + "=" * 60)
    print("  🎉 Phase 2 integration tests passed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
