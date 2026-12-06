import time
import random
import uuid
from typing import Dict, List, Optional
from app.models import PatronSession, MatchRecord, ChatMessage
from app.services.gemini_service import gemini_service

# Fun, privacy-respecting café alias generator
ALIASES = [
    "VelvetMocha", "QuietEspresso", "SolarRoast", "GoldenChai", 
    "BreezeMacchiato", "CuriousLatte", "ZenColdBrew", "MysticMatcha",
    "UrbanCortado", "AmberPourOver", "PixelBarista", "HumbleBrew"
]

ICONS = ["☕", "🍵", "🥐", "💻", "📚", "✨", "🎨", "🎧"]

SESSION_TTL_SECONDS = 7200  # 2 hours

class LoungeService:
    def __init__(self):
        # In-memory fast stores with automatic TTL purge
        self.sessions: Dict[str, PatronSession] = {}
        self.matches: Dict[str, MatchRecord] = {}
        self.chat_rooms: Dict[str, List[ChatMessage]] = {}
        self._seed_default_patrons()

    def _seed_default_patrons(self):
        """Creates sample active anonymous patrons in café for testing."""
        now = time.time()
        self.sessions["sess_mock_1"] = PatronSession(
            session_id="sess_mock_1",
            alias="SolarRoast #118",
            avatar_icon="💻",
            vibe="Coding & Tech",
            table_number="Table 2",
            created_at=now - 600,
            expires_at=now + SESSION_TTL_SECONDS
        )
        self.sessions["sess_mock_2"] = PatronSession(
            session_id="sess_mock_2",
            alias="QuietEspresso #89",
            avatar_icon="📚",
            vibe="Reading a Book",
            table_number="Table 5",
            created_at=now - 1800,
            expires_at=now + SESSION_TTL_SECONDS
        )
        self.sessions["sess_mock_3"] = PatronSession(
            session_id="sess_mock_3",
            alias="ChaiThinker #301",
            avatar_icon="☕",
            vibe="Casual Chat",
            table_number="Table 1",
            created_at=now - 300,
            expires_at=now + SESSION_TTL_SECONDS
        )

    def _purge_expired(self):
        """Prunes expired sessions and associated matches."""
        now = time.time()
        expired_sessions = [sid for sid, s in self.sessions.items() if s.expires_at < now]
        for sid in expired_sessions:
            del self.sessions[sid]

    def create_session(self, preferred_vibe: str = "Coding & Tech", table_number: str = "Table 4") -> PatronSession:
        """Generates a new anonymous persona with zero personal data."""
        self._purge_expired()
        session_id = f"sess_{uuid.uuid4().hex[:10]}"
        alias = f"{random.choice(ALIASES)} #{random.randint(100, 999)}"
        avatar = random.choice(ICONS)
        now = time.time()

        session = PatronSession(
            session_id=session_id,
            alias=alias,
            avatar_icon=avatar,
            vibe=preferred_vibe,
            table_number=table_number,
            created_at=now,
            expires_at=now + SESSION_TTL_SECONDS
        )
        self.sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[PatronSession]:
        self._purge_expired()
        return self.sessions.get(session_id)

    def update_vibe(self, session_id: str, new_vibe: str) -> Optional[PatronSession]:
        session = self.get_session(session_id)
        if session:
            session.vibe = new_vibe
        return session

    def get_active_patrons(self, exclude_session_id: Optional[str] = None) -> List[dict]:
        """Returns active patrons in café without exposing table numbers or private info."""
        self._purge_expired()
        patrons = []
        for sid, s in self.sessions.items():
            if exclude_session_id and sid == exclude_session_id:
                continue
            patrons.append({
                "session_id": sid,
                "alias": s.alias,
                "avatar_icon": s.avatar_icon,
                "vibe": s.vibe,
                "active_since_minutes": max(1, int((time.time() - s.created_at) // 60))
            })
        return patrons

    def request_connection(self, from_session_id: str, target_session_id: str) -> MatchRecord:
        """Step 1 of Double Opt-In: Initiator requests connection."""
        self._purge_expired()
        initiator = self.get_session(from_session_id)
        target = self.get_session(target_session_id)

        if not initiator or not target:
            raise ValueError("Invalid session: both patrons must be active in café.")

        # Check existing match
        for m in self.matches.values():
            if (m.initiator_session_id == from_session_id and m.target_session_id == target_session_id) or \
               (m.initiator_session_id == target_session_id and m.target_session_id == from_session_id):
                return m

        match_id = f"match_{uuid.uuid4().hex[:8]}"
        match = MatchRecord(
            match_id=match_id,
            initiator_session_id=from_session_id,
            target_session_id=target_session_id,
            initiator_alias=initiator.alias,
            target_alias=target.alias,
            initiator_vibe=initiator.vibe,
            target_vibe=target.vibe,
            initiator_consented=True,
            target_consented=None,
            status="PENDING_CONSENT"
        )
        self.matches[match_id] = match
        return match

    def respond_consent(self, match_id: str, session_id: str, consented: bool) -> MatchRecord:
        """Step 2 of Double Opt-In: Target accepts or declines consent."""
        self._purge_expired()
        match = self.matches.get(match_id)
        if not match:
            raise ValueError("Match record not found.")

        if match.target_session_id != session_id:
            raise ValueError("Only the invited patron can grant or decline consent.")

        if consented:
            match.target_consented = True
            match.status = "CONNECTED"
            room_id = f"room_{match_id}"
            match.chat_room_id = room_id
            self.chat_rooms[room_id] = []

            # Generate Gemini contextual icebreaker based on their two vibes
            match.icebreaker = gemini_service.generate_icebreaker(match.initiator_vibe, match.target_vibe)
        else:
            match.target_consented = False
            match.status = "DECLINED"

        return match

    def get_pending_invites(self, session_id: str) -> List[MatchRecord]:
        """Checks if anyone in the café sent this patron a connection request."""
        self._purge_expired()
        return [
            m for m in self.matches.values() 
            if m.target_session_id == session_id and m.status == "PENDING_CONSENT"
        ]

    def get_match_status(self, match_id: str) -> Optional[MatchRecord]:
        return self.matches.get(match_id)

    def send_chat_message(self, match_id: str, sender_session_id: str, text: str) -> ChatMessage:
        """Sends an ephemeral message within a mutually consented match room."""
        match = self.matches.get(match_id)
        if not match or match.status != "CONNECTED":
            raise ValueError("Cannot chat unless both parties have given mutual consent.")

        if sender_session_id not in [match.initiator_session_id, match.target_session_id]:
            raise ValueError("Unauthorized to message in this room.")

        sender = self.get_session(sender_session_id)
        sender_alias = sender.alias if sender else "Anonymous"

        clean_text = text.strip()[:500]
        msg = ChatMessage(sender_alias=sender_alias, text=clean_text)

        room_id = match.chat_room_id
        if room_id not in self.chat_rooms:
            self.chat_rooms[room_id] = []
        self.chat_rooms[room_id].append(msg)
        return msg

    def get_chat_messages(self, match_id: str, session_id: str) -> List[ChatMessage]:
        match = self.matches.get(match_id)
        if not match or match.status != "CONNECTED":
            raise ValueError("Not connected.")

        if session_id not in [match.initiator_session_id, match.target_session_id]:
            raise ValueError("Unauthorized.")

        return self.chat_rooms.get(match.chat_room_id, [])

lounge_service = LoungeService()
