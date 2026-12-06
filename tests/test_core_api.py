"""
Automated Core API & Security Test Suite for The Café Companion.
Tests all endpoints, state machines, and Double Opt-In privacy guardrails.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_healthz_probe():
    """Verify Cloud Run liveness probe."""
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

# --- PlainMenu Tests ---

def test_get_menu_happy_path():
    """Verify PlainMenu returns seeded items with taste meters and ingredients."""
    res = client.get("/api/menu")
    assert res.status_code == 200
    data = res.json()
    assert "items" in data
    assert len(data["items"]) >= 4

    first_item = data["items"][0]
    assert "fancy_name" in first_item
    assert "plain_title" in first_item
    assert "taste_summary" in first_item
    assert "ingredients" in first_item
    assert len(first_item["ingredients"]) > 0
    assert "meters" in first_item
    assert 0 <= first_item["meters"]["sweetness"] <= 100

def test_get_menu_language_switch():
    """Verify menu localization into Hindi (hi) and Spanish (es)."""
    res_hi = client.get("/api/menu?lang=hi")
    assert res_hi.status_code == 200
    assert res_hi.json()["language"] == "hi"

    res_es = client.get("/api/menu?lang=es")
    assert res_es.status_code == 200
    assert res_es.json()["language"] == "es"

def test_get_menu_search_filter():
    """Verify search filter works for both fancy names and plain taste terms."""
    res = client.get("/api/menu?q=espresso")
    assert res.status_code == 200
    items = res.json()["items"]
    assert len(items) > 0

    # Search for non-existent item
    res_empty = client.get("/api/menu?q=xyznonexistentterm123")
    assert res_empty.status_code == 200
    assert len(res_empty.json()["items"]) == 0

def test_decode_custom_menu_item():
    """Verify custom Gemini decoder handles arbitrary complex barista jargon."""
    payload = {
        "fancy_name": "Anaerobic Maceration Geisha with Elderflower Essence",
        "raw_description": "Cold extraction with delicate floral citrus acidity.",
        "target_language": "en"
    }
    res = client.post("/api/menu/decode", json=payload)
    assert res.status_code == 200
    decoded = res.json()["decoded"]
    assert "plain_title" in decoded
    assert "taste_summary" in decoded
    assert "ingredients" in decoded
    assert "meters" in decoded

def test_decode_custom_item_bad_input():
    """Verify input validation rejects empty item name."""
    res = client.post("/api/menu/decode", json={"fancy_name": "   ", "target_language": "en"})
    assert res.status_code == 400

# --- Anonymous Lounge & Double Opt-In Shield Tests ---

def test_join_lounge_anonymity():
    """Verify anonymous session creation without demanding PII."""
    res = client.post("/api/lounge/join", json={"preferred_vibe": "Coding & Tech", "table_number": "Table 4"})
    assert res.status_code == 200
    sess = res.json()["session"]
    assert "session_id" in sess
    assert "alias" in sess
    assert "#" in sess["alias"]  # e.g., VelvetMocha #402
    assert "avatar_icon" in sess
    assert sess["vibe"] == "Coding & Tech"

def test_get_active_vibes_privacy():
    """Verify active patrons list exposes only aliases and vibes, never PII."""
    # Create session A
    sess_a = client.post("/api/lounge/join", json={"preferred_vibe": "Silent Cowork"}).json()["session"]
    
    # Retrieve active patrons excluding session A
    res = client.get(f"/api/lounge/vibes?session_id={sess_a['session_id']}")
    assert res.status_code == 200
    patrons = res.json()["patrons"]
    assert len(patrons) > 0
    for p in patrons:
        assert p["session_id"] != sess_a["session_id"]
        assert "alias" in p
        assert "vibe" in p
        assert "email" not in p
        assert "phone" not in p

def test_double_opt_in_consent_acceptance():
    """
    Test Complete Happy Path of Double Opt-In Consent:
    1. Patron A creates session.
    2. Patron B creates session.
    3. Patron A sends Wave to Patron B -> status is PENDING_CONSENT.
    4. Patron B receives invite and grants Consent -> status is CONNECTED.
    5. Chat room is unlocked and icebreaker is generated.
    6. Both parties can send and read ephemeral chat messages.
    """
    sess_a = client.post("/api/lounge/join", json={"preferred_vibe": "Coding & Tech"}).json()["session"]
    sess_b = client.post("/api/lounge/join", json={"preferred_vibe": "Reading a Book"}).json()["session"]

    # Step 1: Patron A sends Wave
    wave_res = client.post("/api/match/request", json={
        "from_session_id": sess_a["session_id"],
        "target_session_id": sess_b["session_id"]
    })
    assert wave_res.status_code == 200
    match = wave_res.json()["match"]
    match_id = match["match_id"]
    assert match["status"] == "PENDING_CONSENT"
    assert match["initiator_consented"] is True
    assert match["target_consented"] is None

    # Step 2: Patron B checks pending invites
    pending_res = client.get(f"/api/match/pending?session_id={sess_b['session_id']}")
    assert pending_res.status_code == 200
    pending_list = pending_res.json()["pending_matches"]
    assert any(m["match_id"] == match_id for m in pending_list)

    # Step 3: Patron B accepts consent
    consent_res = client.post("/api/match/consent", json={
        "match_id": match_id,
        "session_id": sess_b["session_id"],
        "consented": True
    })
    assert consent_res.status_code == 200
    connected_match = consent_res.json()["match"]
    assert connected_match["status"] == "CONNECTED"
    assert connected_match["chat_room_id"] is not None
    assert connected_match["icebreaker"] is not None

    # Step 4: Ephemeral chat messaging
    send_res = client.post(f"/api/chat/{match_id}/send", json={
        "session_id": sess_a["session_id"],
        "text": "Hello! Loved your reading vibe."
    })
    assert send_res.status_code == 200

    chat_res = client.get(f"/api/chat/{match_id}/messages?session_id={sess_b['session_id']}")
    assert chat_res.status_code == 200
    messages = chat_res.json()["messages"]
    assert len(messages) == 1
    assert messages[0]["text"] == "Hello! Loved your reading vibe."

def test_double_opt_in_consent_decline_security():
    """Verify that declining consent sets status to DECLINED and locks out chat."""
    sess_x = client.post("/api/lounge/join", json={"preferred_vibe": "Casual Chat"}).json()["session"]
    sess_y = client.post("/api/lounge/join", json={"preferred_vibe": "Silent Cowork"}).json()["session"]

    # Wave sent
    match = client.post("/api/match/request", json={
        "from_session_id": sess_x["session_id"],
        "target_session_id": sess_y["session_id"]
    }).json()["match"]
    match_id = match["match_id"]

    # Target declines consent
    decline_res = client.post("/api/match/consent", json={
        "match_id": match_id,
        "session_id": sess_y["session_id"],
        "consented": False
    })
    assert decline_res.status_code == 200
    assert decline_res.json()["match"]["status"] == "DECLINED"

    # Chat MUST be strictly forbidden
    chat_attempt = client.post(f"/api/chat/{match_id}/send", json={
        "session_id": sess_x["session_id"],
        "text": "Are you there?"
    })
    assert chat_attempt.status_code == 403

def test_chat_eavesdropping_prevention():
    """Verify third-party patron C cannot access chat between patrons A and B."""
    sess_a = client.post("/api/lounge/join", json={"preferred_vibe": "Tech"}).json()["session"]
    sess_b = client.post("/api/lounge/join", json={"preferred_vibe": "Tech"}).json()["session"]
    sess_c = client.post("/api/lounge/join", json={"preferred_vibe": "Tech"}).json()["session"]

    # Connect A and B
    match = client.post("/api/match/request", json={
        "from_session_id": sess_a["session_id"],
        "target_session_id": sess_b["session_id"]
    }).json()["match"]
    client.post("/api/match/consent", json={
        "match_id": match["match_id"],
        "session_id": sess_b["session_id"],
        "consented": True
    })

    # Patron C tries to read their messages
    eavesdrop_res = client.get(f"/api/chat/{match['match_id']}/messages?session_id={sess_c['session_id']}")
    assert eavesdrop_res.status_code == 403
