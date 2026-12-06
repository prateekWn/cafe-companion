import os
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import settings
from app.models import (
    DecodeCustomItemRequest, JoinLoungeRequest, MatchRequest, 
    ConsentRequest, SendMessageRequest
)
from app.services.menu_service import menu_service
from app.services.lounge_service import lounge_service

app = FastAPI(
    title="The Café Companion",
    description="Demystifies café menus with Gemini & enables anonymous mutual-consent patron connections.",
    version="1.0.0"
)

# Mount static and templates
templates_dir = os.path.join(os.path.dirname(__file__), "templates")
static_dir = os.path.join(os.path.dirname(__file__), "static")

templates = Jinja2Templates(directory=templates_dir)
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/", response_class=HTMLResponse)
async def serve_homepage(request: Request):
    """Serves the responsive mobile-first Café Companion web page."""
    return templates.TemplateResponse(request=request, name="index.html", context={"app_name": "The Café Companion"})

@app.get("/healthz")
async def health_check():
    """Liveness probe for Cloud Run."""
    return {"status": "healthy", "service": "cafe-companion"}

# --- PlainMenu API ---

@app.get("/api/menu")
async def get_menu(lang: str = Query("en", description="Target language code"), q: str = Query(None, description="Search query")):
    """Returns café menu items stripped of pretension, with plain taste and ingredient breakdowns."""
    items = menu_service.get_all(target_lang=lang, query=q)
    return {"items": items, "language": lang}

@app.post("/api/menu/decode")
async def decode_custom_item(payload: DecodeCustomItemRequest):
    """Decodes any custom or arbitrary café menu item using Gemini."""
    if not payload.fancy_name.strip():
        raise HTTPException(status_code=400, detail="Item name cannot be empty.")
    decoded = menu_service.decode_custom_item(
        fancy_name=payload.fancy_name,
        description=payload.raw_description or "",
        target_lang=payload.target_language
    )
    return {"decoded": decoded.dict()}

# --- Anonymous Lounge & Consent API ---

@app.post("/api/lounge/join")
async def join_lounge(payload: JoinLoungeRequest):
    """Creates an anonymous persona without asking for or storing any personal data."""
    session = lounge_service.create_session(
        preferred_vibe=payload.preferred_vibe,
        table_number=payload.table_number or "Table 4"
    )
    return {"session": session.dict()}

@app.get("/api/lounge/vibes")
async def get_active_vibes(session_id: str = Query(None)):
    """Returns active anonymous patrons in the café and their current vibe."""
    patrons = lounge_service.get_active_patrons(exclude_session_id=session_id)
    return {"patrons": patrons}

@app.post("/api/lounge/vibe/update")
async def update_my_vibe(session_id: str = Query(...), vibe: str = Query(...)):
    """Updates current café vibe."""
    updated = lounge_service.update_vibe(session_id, vibe)
    if not updated:
        raise HTTPException(status_code=404, detail="Session not found.")
    return {"status": "updated", "vibe": updated.vibe}

@app.post("/api/match/request")
async def request_connection(payload: MatchRequest):
    """Initiates an anonymous wave/connection request (Double Opt-In Step 1)."""
    try:
        match = lounge_service.request_connection(payload.from_session_id, payload.target_session_id)
        return {"match": match.dict()}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/match/consent")
async def respond_consent(payload: ConsentRequest):
    """Target patron accepts or declines consent (Double Opt-In Step 2)."""
    try:
        match = lounge_service.respond_consent(payload.match_id, payload.session_id, payload.consented)
        return {"match": match.dict()}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/match/pending")
async def check_pending_invites(session_id: str = Query(...)):
    """Polls for incoming connection requests waiting for consent."""
    pending = lounge_service.get_pending_invites(session_id)
    return {"pending_matches": [m.dict() for m in pending]}

@app.get("/api/match/{match_id}/status")
async def get_match_status(match_id: str):
    """Polls status of an existing match request."""
    match = lounge_service.get_match_status(match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found.")
    return {"match": match.dict()}

@app.get("/api/chat/{match_id}/messages")
async def get_chat_messages(match_id: str, session_id: str = Query(...)):
    """Retrieves ephemeral chat messages once mutual consent is granted."""
    try:
        messages = lounge_service.get_chat_messages(match_id, session_id)
        return {"messages": [m.dict() for m in messages]}
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))

@app.post("/api/chat/{match_id}/send")
async def send_chat_message(match_id: str, payload: SendMessageRequest):
    """Sends an ephemeral message in a mutually consented chat room."""
    try:
        msg = lounge_service.send_chat_message(match_id, payload.session_id, payload.text)
        return {"message": msg.dict()}
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))
