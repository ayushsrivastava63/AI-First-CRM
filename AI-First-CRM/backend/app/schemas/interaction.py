from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, time


# ── Nested Schemas ────────────────────────────────
class MaterialSchema(BaseModel):
    id: Optional[int] = None
    material_name: str

    class Config:
        from_attributes = True


class SampleSchema(BaseModel):
    id: Optional[int] = None
    sample_name: str

    class Config:
        from_attributes = True


# ── Extracted Form Data (from AI Agent) ────────────
class ExtractedFormData(BaseModel):
    """JSON structure that the AI agent returns to populate the form."""

    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    date: Optional[str] = None  # ISO format string
    time: Optional[str] = None  # HH:MM format string
    attendees: Optional[list[str]] = None
    topics_discussed: Optional[str] = None
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    materials: Optional[list[str]] = None
    samples: Optional[list[str]] = None
    ai_suggested_follow_ups: Optional[list[str]] = None


# ── Chat Schemas ──────────────────────────────────
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User's natural language input")


class ChatResponse(BaseModel):
    agent_reply: str
    extracted_form_data: Optional[ExtractedFormData] = None


# ── Interaction CRUD Schemas ──────────────────────
class InteractionCreate(BaseModel):
    hcp_name: str
    interaction_type: str = "Meeting"
    date: Optional[str] = None
    time: Optional[str] = None
    attendees: Optional[list[str]] = []
    topics_discussed: Optional[str] = ""
    sentiment: Optional[str] = "Neutral"
    outcomes: Optional[str] = ""
    follow_up_actions: Optional[str] = ""
    materials: Optional[list[str]] = []
    samples: Optional[list[str]] = []


class InteractionResponse(BaseModel):
    id: int
    hcp_name: str
    interaction_type: str
    date: Optional[str] = None
    time: Optional[str] = None
    attendees: Optional[list[str]] = []
    topics_discussed: Optional[str] = ""
    sentiment: Optional[str] = "Neutral"
    outcomes: Optional[str] = ""
    follow_up_actions: Optional[str] = ""
    materials: list[MaterialSchema] = []
    samples: list[SampleSchema] = []

    class Config:
        from_attributes = True
