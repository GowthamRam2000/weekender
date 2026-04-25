"""Test Hindi voice turn."""
import asyncio
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.services.call_service import CallService
from src.utils.firebase_client import initialize_firebase

TEST_USER_ID = "test_user_001"
TEST_DOC_ID = "test_doc_001"

async def test_hindi():
    initialize_firebase()
    service = CallService()
    
    session = await service.create_session(
        user_id=TEST_USER_ID,
        doc_id=TEST_DOC_ID,
        language="hi",
    )
    print(f"Hindi session: {session.session_id}")
    
    audio_bytes = Path("/tmp/test_hindi.mp3").read_bytes()
    turn = await service.process_turn(session.session_id, TEST_USER_ID, audio_bytes)
    
    print(f"\n📝 User query (STT): See Firestore")
    print(f"🤖 AI Response (Hindi): {turn.text[:200]}...")
    print(f"🔊 Audio: {turn.audio_url}")
    print(f"⏱️  Latency: {turn.latency_ms}ms")

if __name__ == "__main__":
    asyncio.run(test_hindi())
