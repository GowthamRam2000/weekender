"""Test script for 40AI Legal Team - Document classification and analysis."""

import asyncio
import time
from pathlib import Path

# Test the classification and chunking logic directly
from src.graph.legal_graph import classify_document
from src.parsers.chunker import ClauseChunker, CLAUSE_TYPES
from src.parsers.document_parser import DocumentParser

TEST_DIR = Path(__file__).parent / "test_documents"

def test_classification():
    """Test document classification on all generated documents."""
    print("=" * 70)
    print("TEST 1: DOCUMENT CLASSIFICATION")
    print("=" * 70)

    results = []

    for doc_file in sorted(TEST_DIR.glob("*.txt")):
        content = doc_file.read_text(encoding="utf-8")
        doc_type, jurisdiction = classify_document(content, None)

        # Also test with override
        doc_type_override, _ = classify_document(content, "employment")

        results.append({
            "file": doc_file.name,
            "detected_type": doc_type,
            "jurisdiction": jurisdiction,
            "override_type": doc_type_override,
            "language": doc_file.name.split("_")[-1].replace(".txt", ""),
        })

    print(f"\n{'File':<40} {'Detected Type':<20} {'Jurisdiction':<15} {'Override Test':<15}")
    print("-" * 90)
    for r in results:
        print(f"{r['file']:<40} {r['detected_type']:<20} {r['jurisdiction']:<15} {r['override_type']:<15}")

    # Verify expected types
    expected = {
        "employment_contract_en.txt": "employment",
        "rent_agreement_en.txt": "rent_agreement",
        "sale_deed_en.txt": "sale_deed",
        "vendor_agreement_en.txt": "vendor",
        "nda_en.txt": "nda",
        "partnership_deed_en.txt": "partnership",
        "loan_agreement_en.txt": "loan",
        "employment_contract_hi.txt": "employment",
        "rent_agreement_hi.txt": "rent_agreement",
        "employment_contract_ta.txt": "employment",
        "rent_agreement_ta.txt": "rent_agreement",
        "employment_contract_te.txt": "employment",
        "rent_agreement_te.txt": "rent_agreement",
        "employment_contract_bn.txt": "employment",
        "rent_agreement_bn.txt": "rent_agreement",
    }

    print("\n--- Classification Accuracy ---")
    correct = 0
    total = 0
    for r in results:
        exp = expected.get(r["file"], "unknown")
        total += 1
        if r["detected_type"] == exp:
            correct += 1
            status = "✅ PASS"
        else:
            status = f"❌ FAIL (expected: {exp})"
        print(f"  {r['file']}: {status}")

    print(f"\nAccuracy: {correct}/{total} ({correct/total*100:.1f}%)")
    return results


def test_clause_chunking():
    """Test clause chunking on English documents."""
    print("\n" + "=" * 70)
    print("TEST 2: CLAUSE CHUNKING")
    print("=" * 70)

    chunker = ClauseChunker()

    for doc_file in sorted(TEST_DIR.glob("*_en.txt")):
        content = doc_file.read_text(encoding="utf-8")
        clauses = chunker.chunk(content)

        print(f"\n📄 {doc_file.name}")
        print(f"   Total clauses: {len(clauses)}")

        # Count clause types
        type_counts = {}
        for c in clauses:
            if c.clause_type:
                type_counts[c.clause_type] = type_counts.get(c.clause_type, 0) + 1

        if type_counts:
            print(f"   Detected clause types: {dict(sorted(type_counts.items(), key=lambda x: -x[1]))}")
        else:
            print("   No specific clause types detected")

        # Show first few clause headings
        print("   Clause headings:")
        for i, c in enumerate(clauses[:5]):
            heading = c.heading or f"[Clause {i+1}]"
            ctype = c.clause_type or "general"
            print(f"     - {heading[:50]:<50} ({ctype})")

        print(f"   Average clause length: {sum(len(c.text) for c in clauses) // max(len(clauses), 1)} chars")


def test_indian_clause_types():
    """Test that Indian-specific clause types are detected."""
    print("\n" + "=" * 70)
    print("TEST 3: INDIAN-SPECIFIC CLAUSE TYPE DETECTION")
    print("=" * 70)

    chunker = ClauseChunker()

    # Test document with Indian legal terms
    indian_text = """
1. STAMP DUTY
The purchaser shall bear all stamp duty as per the Maharashtra Stamp Act, 1958.

2. REGISTRATION
This document shall be registered with the Sub-Registrar of Assurances within 30 days.

3. RERA COMPLIANCE
The property is registered under MahaRERA with registration number P52100012345.

4. GST
Goods and Services Tax at 18% shall be applicable on all invoices.

5. PF AND ESI
The employer shall contribute to Employees Provident Fund and Employee State Insurance.

6. SEBI REGULATIONS
The company shall comply with SEBI (Listing Obligations and Disclosure Requirements) Regulations, 2015.
"""

    clauses = chunker.chunk(indian_text)
    print(f"\n📄 Synthetic Indian legal document")
    print(f"   Total clauses: {len(clauses)}")

    indian_types = ["stamp_duty", "registration", "rera", "tax", "pf_esi", "sebi"]
    found_types = {c.clause_type for c in clauses if c.clause_type in indian_types}

    print(f"\n   Indian clause types detected:")
    for it in indian_types:
        status = "✅" if it in found_types else "❌"
        print(f"     {status} {it}")

    print(f"\n   Detection rate: {len(found_types)}/{len(indian_types)} ({len(found_types)/len(indian_types)*100:.0f}%)")


def test_jurisdiction_detection():
    """Test jurisdiction detection accuracy."""
    print("\n" + "=" * 70)
    print("TEST 4: JURISDICTION DETECTION")
    print("=" * 70)

    test_cases = [
        ("This contract is governed by the laws of India.", "india"),
        ("Governing law: State of California, USA.", "us"),
        ("This agreement shall be construed in accordance with English law.", "uk"),
        ("The parties agree to Singapore courts.", "singapore"),
        ("Dubai International Financial Centre (DIFC) jurisdiction.", "uae"),
        ("Subject to Mumbai High Court jurisdiction.", "india"),
        ("Delhi jurisdiction applies.", "india"),
    ]

    print(f"\n{'Text Snippet':<60} {'Detected':<12} {'Expected':<12} {'Status':<8}")
    print("-" * 100)

    correct = 0
    for text, expected in test_cases:
        _, jurisdiction = classify_document(text, None)
        status = "✅ PASS" if jurisdiction == expected else "❌ FAIL"
        if jurisdiction == expected:
            correct += 1
        snippet = text[:55] + "..." if len(text) > 55 else text
        print(f"{snippet:<60} {jurisdiction:<12} {expected:<12} {status:<8}")

    print(f"\nAccuracy: {correct}/{len(test_cases)} ({correct/len(test_cases)*100:.1f}%)")


def test_document_type_override():
    """Test that document type override works correctly."""
    print("\n" + "=" * 70)
    print("TEST 5: DOCUMENT TYPE OVERRIDE")
    print("=" * 70)

    # Use a rent agreement text but override to employment
    rent_text = (TEST_DIR / "rent_agreement_en.txt").read_text(encoding="utf-8")

    auto_type, _ = classify_document(rent_text, None)
    override_type, _ = classify_document(rent_text, "employment")
    forced_type, _ = classify_document(rent_text, "saas")

    print(f"\n📄 rent_agreement_en.txt:")
    print(f"   Auto-detected:    {auto_type}")
    print(f"   Override='employment': {override_type}")
    print(f"   Override='saas':       {forced_type}")

    assert auto_type == "rent_agreement", f"Expected rent_agreement, got {auto_type}"
    assert override_type == "employment", f"Expected employment, got {override_type}"
    assert forced_type == "saas", f"Expected saas, got {forced_type}"
    print("\n   ✅ All override tests passed")


def test_multilingual_content():
    """Test that multilingual documents are handled."""
    print("\n" + "=" * 70)
    print("TEST 6: MULTILINGUAL DOCUMENT HANDLING")
    print("=" * 70)

    langs = ["hi", "ta", "te", "bn"]

    for lang in langs:
        emp_file = TEST_DIR / f"employment_contract_{lang}.txt"
        rent_file = TEST_DIR / f"rent_agreement_{lang}.txt"

        print(f"\n🌐 Language: {lang.upper()}")

        for f in [emp_file, rent_file]:
            if f.exists():
                content = f.read_text(encoding="utf-8")
                doc_type, jurisdiction = classify_document(content, None)
                print(f"   📄 {f.name}: type={doc_type}, jurisdiction={jurisdiction}")

                # Basic sanity check
                assert jurisdiction == "india", f"Expected india, got {jurisdiction}"
                assert doc_type in ["employment", "rent_agreement"], f"Unexpected type: {doc_type}"

    print("\n   ✅ All multilingual tests passed")


def test_error_handling():
    """Test error handling with invalid/empty documents."""
    print("\n" + "=" * 70)
    print("TEST 7: ERROR HANDLING")
    print("=" * 70)

    chunker = ClauseChunker()

    # Empty document
    empty_clauses = chunker.chunk("")
    print(f"\n   Empty document clauses: {len(empty_clauses)} (expected: 0)")
    assert len(empty_clauses) == 0, "Expected 0 clauses for empty text"

    # Very short document
    short_clauses = chunker.chunk("This is a contract.")
    print(f"   Short document clauses: {len(short_clauses)} (expected: 0, too short)")

    # Document with no recognizable clauses
    gibberish = chunker.chunk("Lorem ipsum dolor sit amet. " * 50)
    print(f"   Gibberish document clauses: {len(gibberish)} (general text)")

    print("\n   ✅ Error handling tests passed")


async def main():
    print("\n" + "🧪" * 35)
    print("40AI LEGAL TEAM - COMPREHENSIVE TEST SUITE")
    print("🧪" * 35 + "\n")

    start_time = time.time()

    test_classification()
    test_clause_chunking()
    test_indian_clause_types()
    test_jurisdiction_detection()
    test_document_type_override()
    test_multilingual_content()
    test_error_handling()

    elapsed = time.time() - start_time
    print("\n" + "=" * 70)
    print(f"✅ ALL TESTS COMPLETED IN {elapsed:.2f}s")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
