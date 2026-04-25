"""Quick debug script to test agent Sarvam calls in server context."""

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from src.agents.specialists import CorporateAgent
from src.parsers.chunker import ClauseChunker


async def main():
    print("Testing CorporateAgent with sample clauses...")

    sample = """
# 1. Definitions
"Affiliate" means any entity that controls, is controlled by, or is under common control.

# 2. Term and Renewal
This Agreement shall commence on the Effective Date and continue for one year.
The Agreement will automatically renew for successive one-year periods.

# 3. Limitation of Liability
Company's total liability shall not exceed the total amount paid by Customer.
Company's liability for data breach is UNLIMITED.

# 4. Intellectual Property
All work product shall be deemed "works made for hire" and belong to Company.
"""

    chunker = ClauseChunker()
    clauses = chunker.chunk(sample)
    print(f"Chunks: {len(clauses)}")

    agent = CorporateAgent()
    output = await agent.analyze(clauses=clauses, language="en", jurisdiction="us")

    print(f"\nAgent output:")
    print(f"  Confidence: {output.confidence}")
    print(f"  Findings: {len(output.findings)}")
    print(f"  Overall: {output.overall_assessment[:200]}")
    for f in output.findings:
        print(f"\n  - {f.clause_id}: {f.risk_rating.value}")
        print(f"    Rationale: {f.rationale[:100]}")
        print(f"    Proposed: {f.proposed_text[:100]}")


if __name__ == "__main__":
    asyncio.run(main())
