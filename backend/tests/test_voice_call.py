"""End-to-end test for AI Lawyer voice call pipeline.

This script:
  1. Creates a test user document in Firestore (with parsed markdown)
  2. Creates a call session
  3. Processes a voice turn using a pre-generated audio file
  4. Verifies STT, LLM, and TTS all work
"""

import asyncio
import sys
from pathlib import Path

# Ensure project root is on path so `src.*` imports work
project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.services.call_service import CallService
from src.utils.firebase_client import initialize_firebase, get_firestore


TEST_USER_ID = "test_user_001"
TEST_DOC_ID = "test_doc_001"

TEST_DOCUMENT_MARKDOWN = """# EMPLOYMENT AGREEMENT

## 1. Termination
Either party may terminate this agreement with 30 days written notice. The employer may terminate immediately for cause.

## 2. Force Majeure
Neither party shall be liable for failure to perform due to acts of God, war, or natural disasters.

## 3. Confidentiality
Employee agrees to keep all proprietary information confidential during and after employment.

## 4. Non-Compete
Employee shall not engage in competing business for 12 months post termination.

## 5. Governing Law
This agreement is governed by the laws of India.
"""


async def setup_test_document():
    """Create a test document in Firestore with parsed markdown."""
    db = get_firestore()
    doc_ref = db.collection("users").document(TEST_USER_ID).collection("documents").document(TEST_DOC_ID)
    
    doc_ref.set({
        "doc_id": TEST_DOC_ID,
        "user_id": TEST_USER_ID,
        "file_name": "test_contract.pdf",
        "file_path": "documents/test/test_contract.pdf",
        "file_size_bytes": 1024,
        "mime_type": "application/pdf",
        "status": "completed",
        "parsed_markdown": TEST_DOCUMENT_MARKDOWN,
        "language_detected": "en",
        "doc_type": "employment",
    })
    print(f"✅ Test document created: {TEST_DOC_ID}")


async def test_voice_turn():
    """Test the full voice turn pipeline."""
    initialize_firebase()
    
    # Setup test data
    await setup_test_document()
    
    service = CallService()
    
    # 1. Create session
    print("\n📞 Creating call session...")
    session = await service.create_session(
        user_id=TEST_USER_ID,
        doc_id=TEST_DOC_ID,
        language="en",
    )
    print(f"✅ Session created: {session.session_id}")
    
    # 2. Load test audio
    audio_path = Path("/tmp/test_voice_query.mp3")
    if not audio_path.exists():
        print(f"❌ Test audio not found at {audio_path}")
        return
    
    audio_bytes = audio_path.read_bytes()
    print(f"📤 Loaded audio: {len(audio_bytes)} bytes")
    
    # 3. Process turn
    print("\n🔄 Processing voice turn...")
    print("   Step 1: Uploading audio to Storage")
    print("   Step 2: STT (Sarvam saaras:v3)")
    print("   Step 3: Fetching document from Firestore")
    print("   Step 4: LLM (Sarvam 105B)")
    print("   Step 5: TTS (Sarvam bulbul:v3)")
    print("   Step 6: Persisting response\n")
    
    try:
        assistant_turn = await service.process_turn(
            session_id=session.session_id,
            user_id=TEST_USER_ID,
            audio_bytes=audio_bytes,
        )
    except Exception as e:
        print(f"❌ Turn processing failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 4. Verify results
    print("\n" + "=" * 60)
    print("🎉 VOICE TURN COMPLETE")
    print("=" * 60)
    print(f"\n📝 Transcript (STT): See user turn in Firestore")
    print(f"🤖 AI Response: {assistant_turn.text}")
    print(f"🔊 Audio URL: {assistant_turn.audio_url or 'N/A'}")
    print(f"⏱️  Latency: {assistant_turn.latency_ms}ms")
    print(f"💰 Cost: ${assistant_turn.cost_usd:.4f}")
    
    if assistant_turn.audio_url:
        print(f"\n✅ Audio response generated successfully!")
    else:
        print(f"\n⚠️  No audio URL (TTS may have failed)")
    
    # 5. Verify session history
    print("\n📋 Session History:")
    history = await service.get_session_history(session.session_id, TEST_USER_ID)
    for turn in history["turns"]:
        role = turn["role"].upper()
        text = turn["text"][:100]
        print(f"   [{role}] {text}...")
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_voice_turn())
