"""Comprehensive endpoint tests for the 40AI Legal Team backend.

Tests all FastAPI endpoints with real inputs and validates responses.
Usage:
    uv run python backend/tests/test_endpoints.py

Requires:
    - Backend server running (or use run_server flag)
    - Valid .env with Sarvam API key and Firebase credentials
"""

import asyncio
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx

# Add project root
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

# Server config
BASE_URL = "http://localhost:8000"
TEST_USER_ID = "test_user_001"
AUTH_HEADERS = {"Authorization": "Bearer anonymous"}


class Colors:
    OK = "\033[92m"
    FAIL = "\033[91m"
    WARN = "\033[93m"
    INFO = "\033[94m"
    RESET = "\033[0m"


def log_pass(msg: str) -> None:
    print(f"   {Colors.OK}✅ PASS{Colors.RESET} — {msg}")


def log_fail(msg: str, detail: str = "") -> None:
    print(f"   {Colors.FAIL}❌ FAIL{Colors.RESET} — {msg}")
    if detail:
        print(f"      {Colors.FAIL}{detail}{Colors.RESET}")


def log_info(msg: str) -> None:
    print(f"   {Colors.INFO}ℹ️  INFO{Colors.RESET} — {msg}")


# ------------------------------------------------------------------
# Test 1: Health Check
# ------------------------------------------------------------------
async def test_health() -> bool:
    """Test GET /health"""
    print("\n🏥 Test 1: GET /health")
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(f"{BASE_URL}/health")
            if resp.status_code != 200:
                log_fail("Non-200 status", f"{resp.status_code}: {resp.text[:200]}")
                return False

            data = resp.json()
            if "status" not in data:
                log_fail("Missing status field")
                return False

            log_pass(f"Status: {data['status']}, Version: {data.get('version')}")
            services = data.get("services", {})
            for svc, status in services.items():
                icon = "✅" if status == "ok" else "⚠️"
                print(f"      {icon} {svc}: {status}")
            return True
    except Exception as e:
        log_fail("Exception", str(e))
        return False


# ------------------------------------------------------------------
# Test 2: Upload Document (triggers analysis)
# ------------------------------------------------------------------
async def test_upload() -> tuple[bool, str | None]:
    """Test POST /upload with a sample contract text file."""
    print("\n📤 Test 2: POST /upload")

    # Create a sample contract text file
    sample_contract = b"""SOFTWARE AS A SERVICE AGREEMENT

This SaaS Agreement is entered into as of January 1, 2024.

1. DEFINITIONS
"Service" means the cloud-based software platform provided by Company.

2. TERM AND AUTO-RENEWAL
This Agreement shall commence on the Effective Date and continue for one (1) year.
The Agreement will automatically renew for successive one-year periods unless either party provides notice.

3. LIMITATION OF LIABILITY
Company's total liability shall not exceed the total amount paid by Customer in the twelve (12) months preceding the claim.
NOTWITHSTANDING THE FOREGOING, COMPANY'S LIABILITY FOR BREACH OF DATA SECURITY SHALL BE UNLIMITED.

4. INTELLECTUAL PROPERTY
All work product, deliverables, and customizations shall be deemed "works made for hire" and shall belong exclusively to Company.
Customer hereby assigns all right, title, and interest in any Feedback to Company.

5. DATA PROTECTION
Company may process personal data in accordance with its Privacy Policy.
Customer consents to the transfer of personal data outside the European Economic Area.

6. GOVERNING LAW
This Agreement shall be governed by the laws of the State of California.
"""

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            files = {"file": ("test-saas-contract.txt", sample_contract, "text/plain")}
            data = {"user_id": TEST_USER_ID, "language": "en"}

            resp = await client.post(f"{BASE_URL}/upload", data=data, files=files, headers=AUTH_HEADERS)
            if resp.status_code != 200:
                log_fail("Non-200 status", f"{resp.status_code}: {resp.text[:300]}")
                return False, None

            result = resp.json()
            doc_id = result.get("doc_id")
            log_pass(f"Upload accepted — doc_id: {doc_id}")
            log_info(f"Status: {result.get('status')}")
            log_info(f"Message: {result.get('message')}")
            return True, doc_id
    except Exception as e:
        log_fail("Exception", str(e))
        return False, None


# ------------------------------------------------------------------
# Test 3: Check Document Status
# ------------------------------------------------------------------
async def test_status(doc_id: str, max_polls: int = 6) -> bool:
    """Poll GET /status until analysis completes or max polls reached."""
    print(f"\n📊 Test 3: GET /status/{TEST_USER_ID}/{doc_id}")

    async with httpx.AsyncClient(timeout=30) as client:
        for i in range(max_polls):
            try:
                resp = await client.get(
                    f"{BASE_URL}/status/{TEST_USER_ID}/{doc_id}",
                    headers=AUTH_HEADERS,
                )
                if resp.status_code != 200:
                    log_fail(f"Poll {i+1}: Non-200", f"{resp.status_code}: {resp.text[:200]}")
                    return False

                data = resp.json()
                status = data.get("status", "unknown")
                log_info(f"Poll {i+1}: status={status}")

                if status == "completed":
                    log_pass("Analysis completed!")
                    # Show summary
                    redlines = data.get("redlines", [])
                    disagreements = data.get("disagreements", [])
                    risk = data.get("risk_summary", {})
                    print(f"      📋 Redlines: {len(redlines)}")
                    print(f"      ⚡ Disagreements: {len(disagreements)}")
                    print(f"      📈 Risk: critical={risk.get('critical_count',0)} high={risk.get('high_count',0)}")
                    pdf_url = data.get("redline_pdf_url")
                    if pdf_url:
                        print(f"      📄 PDF: {pdf_url}")
                    return True
                elif status == "failed":
                    log_fail("Analysis failed")
                    return False

                await asyncio.sleep(15)  # Wait between polls
            except Exception as e:
                log_fail(f"Poll {i+1} exception", str(e))
                return False

    log_warn(f"Max polls ({max_polls}) reached — analysis still running")
    return False


# ------------------------------------------------------------------
# Test 4: Upload with Different Language
# ------------------------------------------------------------------
async def test_upload_hindi() -> bool:
    """Test POST /upload with Hindi language preference."""
    print("\n📤 Test 4: POST /upload (Hindi language)")

    sample = b"""SaaS AGREEMENT

1. LIABILITY
Company ki liability unlimited hai.

2. AUTO-RENEWAL
Yeh agreement automatically renew hogi.
"""

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            files = {"file": ("test-hindi-contract.txt", sample, "text/plain")}
            data = {"user_id": TEST_USER_ID, "language": "hi"}

            resp = await client.post(f"{BASE_URL}/upload", data=data, files=files, headers=AUTH_HEADERS)
            if resp.status_code != 200:
                log_fail("Non-200", f"{resp.status_code}: {resp.text[:200]}")
                return False

            result = resp.json()
            log_pass(f"Hindi upload accepted — doc_id: {result.get('doc_id')}")
            return True
    except Exception as e:
        log_fail("Exception", str(e))
        return False


# ------------------------------------------------------------------
# Test 5: Error Cases
# ------------------------------------------------------------------
async def test_error_cases() -> bool:
    """Test error handling."""
    print("\n🚨 Test 5: Error Cases")
    all_ok = True

    async with httpx.AsyncClient(timeout=10) as client:
        # Missing user_id
        resp = await client.post(
            f"{BASE_URL}/upload",
            files={"file": ("test.txt", b"data")},
            headers=AUTH_HEADERS,
        )
        if resp.status_code == 422:
            log_pass("Missing user_id → 422 Unprocessable Entity")
        else:
            log_fail(f"Expected 422, got {resp.status_code}")
            all_ok = False

        # Non-existent document
        resp = await client.get(
            f"{BASE_URL}/status/{TEST_USER_ID}/nonexistent_doc_12345",
            headers=AUTH_HEADERS,
        )
        if resp.status_code == 404:
            log_pass("Non-existent doc → 404 Not Found")
        else:
            log_fail(f"Expected 404, got {resp.status_code}")
            all_ok = False

    return all_ok


def log_warn(msg: str) -> None:
    print(f"   {Colors.WARN}⚠️  WARN{Colors.RESET} — {msg}")


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------
async def main() -> int:
    print("=" * 60)
    print("  40AI Legal Team — Comprehensive Endpoint Tests")
    print("=" * 60)
    print(f"  Base URL: {BASE_URL}")
    print(f"  Test User: {TEST_USER_ID}")
    print("=" * 60)

    results = []

    # Test 1: Health
    results.append(("Health Check", await test_health()))

    # Test 2: Upload (English)
    upload_ok, doc_id = await test_upload()
    results.append(("Upload (English)", upload_ok))

    # Test 3: Status polling (if upload succeeded)
    if doc_id and upload_ok:
        results.append(("Status + Analysis", await test_status(doc_id)))
    else:
        results.append(("Status + Analysis", False))

    # Test 4: Upload (Hindi)
    results.append(("Upload (Hindi)", await test_upload_hindi()))

    # Test 5: Error cases
    results.append(("Error Handling", await test_error_cases()))

    # Summary
    print("\n" + "=" * 60)
    print("  Results Summary")
    print("=" * 60)
    all_passed = True
    for name, ok in results:
        status = f"{Colors.OK}✅ PASS" if ok else f"{Colors.FAIL}❌ FAIL"
        print(f"  {status}{Colors.RESET} — {name}")
        if not ok:
            all_passed = False

    print("=" * 60)
    if all_passed:
        print(f"  {Colors.OK}🎉 All endpoint tests passed!{Colors.RESET}")
        return 0
    else:
        print(f"  {Colors.FAIL}⚠️  Some tests failed.{Colors.RESET}")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
