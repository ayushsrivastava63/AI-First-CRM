"""
FastAPI REST API Routes.

POST /api/chat            — Send message to AI agent
POST /api/interactions    — Save interaction to database
GET  /api/interactions/{id} — Fetch a logged interaction
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.interaction import (
    ChatRequest,
    ChatResponse,
    InteractionCreate,
    InteractionResponse,
    ExtractedFormData,
)
from app.services.interaction import (
    create_interaction,
    get_interaction,
    interaction_to_response,
)
from app.agent.graph import run_agent

router = APIRouter(prefix="/api", tags=["CRM"])

# In-memory store for current chat session's form data
# In production, use Redis or session-based storage
_session_form_data: dict = {}


@router.post("/chat", response_model=ChatResponse)
def chat_with_agent(request: ChatRequest):
    """
    Receives natural language input from the frontend chat,
    triggers the LangGraph agent, executes necessary tools,
    and returns both the agent's text response and the updated
    extracted_form_data JSON.
    """
    global _session_form_data

    try:
        result = run_agent(
            user_message=request.message,
            current_form_data=_session_form_data,
        )

        # Update session form data with new extractions
        if result.get("extracted_form_data"):
            _session_form_data.update(result["extracted_form_data"])

        return ChatResponse(
            agent_reply=result["agent_reply"],
            extracted_form_data=ExtractedFormData(**_session_form_data)
            if _session_form_data
            else None,
        )
    except Exception as e:
        # If agent fails (e.g., no API key), return a helpful error
        error_msg = str(e)
        if "api_key" in error_msg.lower() or "authentication" in error_msg.lower():
            return ChatResponse(
                agent_reply="⚠️ AI Agent is not configured. Please set your GROQ_API_KEY in the backend/.env file. Get a free key at https://console.groq.com",
                extracted_form_data=None,
            )
        return ChatResponse(
            agent_reply=f"I encountered an error processing your request: {error_msg}",
            extracted_form_data=ExtractedFormData(**_session_form_data)
            if _session_form_data
            else None,
        )


@router.post("/interactions", response_model=InteractionResponse)
def save_interaction(data: InteractionCreate, db: Session = Depends(get_db)):
    """
    Saves the final structured form data into the database,
    including materials and samples.
    """
    global _session_form_data

    interaction = create_interaction(db, data)
    # Clear session form data after successful save
    _session_form_data = {}
    return interaction_to_response(interaction)


@router.get("/interactions/{interaction_id}", response_model=InteractionResponse)
def fetch_interaction(interaction_id: int, db: Session = Depends(get_db)):
    """Fetches a logged interaction by its ID."""
    interaction = get_interaction(db, interaction_id)
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction_to_response(interaction)


@router.post("/chat/reset")
def reset_chat():
    """Reset the current chat session's extracted data."""
    global _session_form_data
    _session_form_data = {}
    return {"status": "ok", "message": "Chat session reset"}
