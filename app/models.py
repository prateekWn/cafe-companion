from typing import List, Optional, Dict
from pydantic import BaseModel, Field
import time

# --- PlainMenu Models ---
class TasteMeters(BaseModel):
    sweetness: int = Field(ge=0, le=100)
    bitterness: int = Field(ge=0, le=100)
    acidity: int = Field(ge=0, le=100)
    creaminess: int = Field(default=0, ge=0, le=100)

class DecodedTaste(BaseModel):
    plain_title: str
    taste_summary: str
    ingredients: List[str]
    allergens: List[str]
    caffeine_level: str
    meters: TasteMeters

class MenuItem(BaseModel):
    id: str
    fancy_name: str
    category: str
    price: str
    raw_description: str
    preset_taste: DecodedTaste
    translations: Dict[str, DecodedTaste] = Field(default_factory=dict)

class DecodeCustomItemRequest(BaseModel):
    fancy_name: str
    raw_description: Optional[str] = ""
    target_language: str = "en"

# --- Anonymous Lounge & Consent Models ---
class PatronSession(BaseModel):
    session_id: str
    alias: str
    avatar_icon: str
    vibe: str
    table_number: Optional[str] = "Table 4"
    created_at: float = Field(default_factory=time.time)
    expires_at: float

class JoinLoungeRequest(BaseModel):
    preferred_vibe: str = "Coding & Tech"
    table_number: Optional[str] = "Table 4"

class MatchRequest(BaseModel):
    from_session_id: str
    target_session_id: str

class ConsentRequest(BaseModel):
    match_id: str
    session_id: str
    consented: bool

class MatchRecord(BaseModel):
    match_id: str
    initiator_session_id: str
    target_session_id: str
    initiator_alias: str
    target_alias: str
    initiator_vibe: str
    target_vibe: str
    initiator_consented: bool
    target_consented: Optional[bool] = None
    status: str  # PENDING_CONSENT, CONNECTED, DECLINED
    chat_room_id: Optional[str] = None
    icebreaker: Optional[str] = None
    created_at: float = Field(default_factory=time.time)

class ChatMessage(BaseModel):
    sender_alias: str
    text: str
    timestamp: float = Field(default_factory=time.time)

class SendMessageRequest(BaseModel):
    session_id: str
    text: str
