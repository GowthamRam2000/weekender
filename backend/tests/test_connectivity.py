"""Phase 1 connectivity test script.

Validates access to all external services:
1. Sarvam 105B Chat API
2. Sarvam Vision / Document Intelligence API (via SDK)
3. Firebase Firestore
4. Firebase Storage

Usage from project root:
    uv run python backend/tests/test_connectivity.py

Requires backend/.env file with valid credentials.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add project root to path (where src/ lives)
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT_DIR))

from dotenv import load_dotenv

# Load .env from backend directory
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(ENV_PATH)

from src.utils.firebase_client import get_firestore, get_storage_bucket, initialize_firebase
from src.utils.sarvam_client import SarvamClient


async def test_sarvam_chat() -> bool:
    """Test Sarvam 105B chat completion."""
    print("\n🧠 Testing Sarvam 105B Chat API...")
    try:
        client = SarvamClient()
        text = await client.chat_completion_text(
            messages=[
                {"role": "system", "content": "You are a legal analyst."},
                {"role": "user", "content": "List 3 key risks in a SaaS agreement. Reply in one sentence."},
            ],
            max_tokens=200,
        )
        print(f"   ✅ Chat OK — Response: {text[:120]}...")
        await client.close()
        return True
    except Exception as e:
        print(f"   ❌ Chat FAILED: {e}")
        return False


def test_sarvam_vision() -> bool:
    """Test Sarvam Vision / Document Intelligence SDK initialisation."""
    print("\n👁️  Testing Sarvam Vision API (SDK init)...")
    try:
        client = SarvamClient()
        # Just verify the SDK client can be created
        sdk = client._get_sdk_client()
        print(f"   ✅ Vision SDK OK — Client type: {type(sdk).__name__}")
        return True
    except Exception as e:
        print(f"   ❌ Vision FAILED: {e}")
        return False


def test_firebase_firestore() -> bool:
    """Test Firebase Firestore connectivity."""
    print("\n🔥 Testing Firebase Firestore...")
    try:
        initialize_firebase()
        db = get_firestore()
        # Write a test doc
        test_ref = db.collection("_connectivity_tests").document("test")
        test_ref.set({"timestamp": firestore.SERVER_TIMESTAMP, "ok": True})
        # Read it back
        doc = test_ref.get()
        if doc.exists:
            print("   ✅ Firestore OK — Read/Write verified")
            test_ref.delete()
            return True
        else:
            print("   ⚠️  Firestore write succeeded but read returned empty")
            return False
    except Exception as e:
        print(f"   ❌ Firestore FAILED: {e}")
        return False


def test_firebase_storage() -> bool:
    """Test Firebase Storage connectivity."""
    print("\n☁️  Testing Firebase Storage...")
    try:
        bucket = get_storage_bucket()
        # List blobs (lightweight check)
        blobs = list(bucket.list_blobs(max_results=1))
        print(f"   ✅ Storage OK — Bucket accessible ({bucket.name})")
        return True
    except Exception as e:
        print(f"   ❌ Storage FAILED: {e}")
        return False


async def main() -> int:
    """Run all connectivity tests."""
    print("=" * 60)
    print("  40AI Legal Team — Phase 1 Service Connectivity Tests")
    print("=" * 60)
    print(f"  Project root: {ROOT_DIR}")
    print(f"  Env file: {ENV_PATH}")
    print(f"  Env loaded: SARVAM_API_KEY={'set' if os.getenv('SARVAM_API_KEY') else 'NOT SET'}")
    print(f"  FIREBASE_PROJECT_ID={'set' if os.getenv('FIREBASE_PROJECT_ID') else 'NOT SET'}")

    results = []

    # Test Sarvam Chat
    results.append(("Sarvam 105B Chat", await test_sarvam_chat()))

    # Test Sarvam Vision (SDK init only)
    results.append(("Sarvam Vision SDK", test_sarvam_vision()))

    # Test Firebase Firestore
    results.append(("Firebase Firestore", test_firebase_firestore()))

    # Test Firebase Storage
    results.append(("Firebase Storage", test_firebase_storage()))

    print("\n" + "=" * 60)
    print("  Results Summary")
    print("=" * 60)
    all_passed = True
    for name, ok in results:
        status = "✅ PASS" if ok else "❌ FAIL"
        print(f"  {status} — {name}")
        if not ok:
            all_passed = False

    print("=" * 60)
    if all_passed:
        print("  🎉 All services connected! Phase 1 complete.")
        return 0
    else:
        print("  ⚠️  Some services failed. Check your .env credentials.")
        return 1


if __name__ == "__main__":
    import firebase_admin
    from firebase_admin import firestore

    exit_code = asyncio.run(main())
    sys.exit(exit_code)
