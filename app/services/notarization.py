import uuid


def mock_notarize_event(event_hash: str) -> str:
    return f"mock_iota_tx_{uuid.uuid4().hex[:12]}"