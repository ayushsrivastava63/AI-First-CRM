"""
Five LangGraph tools for the AI-First CRM Agent.

1. log_interaction_tool    — Extract entities from chat → structured JSON
2. edit_interaction_tool   — Modify existing extracted data via chat command
3. summarize_voice_note_tool — Summarize transcribed text → bullet points
4. infer_sentiment_tool    — Classify sentiment as Positive/Neutral/Negative
5. generate_follow_ups_tool — Suggest follow-up tasks from outcomes
"""

import json
from datetime import datetime, timedelta
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from app.config import settings


def _get_llm():
    """Get a fresh LLM instance for tool-internal calls."""
    return ChatGroq(
        model=settings.LLM_MODEL,
        api_key=settings.GROQ_API_KEY,
        temperature=0.1,
    )


@tool
def log_interaction_tool(user_message: str) -> str:
    """Extract structured interaction data from a user's natural language description.

    Takes unstructured chat text about a healthcare provider (HCP) interaction and
    uses the LLM to extract entities like HCP Name, Date, Topics, Sentiment, etc.
    Returns a structured JSON that can populate the CRM form.

    Args:
        user_message: The user's natural language description of an HCP interaction.
    """
    llm = _get_llm()
    today = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M")

    extraction_prompt = f"""You are a data extraction assistant for a pharmaceutical CRM system.
Today's date is {today} and current time is {current_time}.

Extract structured data from the following interaction description. Return ONLY a valid JSON object with these fields (use null for missing fields):

{{
    "hcp_name": "Doctor's full name",
    "interaction_type": "Meeting or Call or Email or Video Conference",
    "date": "YYYY-MM-DD format (interpret 'yesterday', 'last week', etc. relative to today {today})",
    "time": "HH:MM format (24-hour)",
    "attendees": ["list", "of", "attendee", "names"],
    "topics_discussed": "Key discussion points as text",
    "sentiment": "Positive or Neutral or Negative",
    "outcomes": "Key outcomes or agreements",
    "follow_up_actions": "Any mentioned follow-up tasks",
    "materials": ["list of shared materials/brochures"],
    "samples": ["list of distributed drug samples"]
}}

User description: {user_message}

Return ONLY the JSON object, no other text."""

    response = llm.invoke(extraction_prompt)
    raw = response.content.strip()

    # Clean up the response - extract JSON from potential markdown
    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()

    try:
        data = json.loads(raw)
        return json.dumps(data)
    except json.JSONDecodeError:
        return json.dumps({"error": "Could not parse extraction", "raw": raw})


@tool
def edit_interaction_tool(edit_instruction: str, current_data_json: str) -> str:
    """Modify existing logged interaction data based on a user's edit command.

    Takes the user's edit instruction (e.g., 'Change the date to tomorrow')
    and the current form data, then returns the updated JSON.

    Args:
        edit_instruction: The user's edit command in natural language.
        current_data_json: The current form data as a JSON string.
    """
    llm = _get_llm()
    today = datetime.now().strftime("%Y-%m-%d")
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")

    edit_prompt = f"""You are a data editing assistant. Today is {today}, tomorrow is {tomorrow}.

Current interaction data:
{current_data_json}

User wants to make this change: "{edit_instruction}"

Apply the requested change and return the COMPLETE updated JSON object.
Return ONLY the JSON object, no other text."""

    response = llm.invoke(edit_prompt)
    raw = response.content.strip()

    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()

    try:
        data = json.loads(raw)
        return json.dumps(data)
    except json.JSONDecodeError:
        return json.dumps({"error": "Could not parse edit result", "raw": raw})


@tool
def summarize_voice_note_tool(transcribed_text: str) -> str:
    """Summarize raw transcribed voice note text into concise bullet points.

    Takes raw transcribed text from a voice note and returns concise,
    structured bullet points suitable for the 'Topics Discussed' field.

    Args:
        transcribed_text: The raw transcribed text from a voice note.
    """
    llm = _get_llm()

    summary_prompt = f"""You are a medical note summarizer. Convert the following raw transcribed voice note
into concise, professional bullet points suitable for a CRM 'Topics Discussed' field.

Keep it factual, remove filler words, and organize by topic.

Transcribed text:
{transcribed_text}

Return bullet points as a plain text list (one bullet per line, using • as bullet character)."""

    response = llm.invoke(summary_prompt)
    return response.content.strip()


@tool
def infer_sentiment_tool(interaction_context: str) -> str:
    """Analyze the interaction context and classify the HCP's sentiment.

    Analyzes the chat context and interaction details to automatically
    classify the sentiment as Positive, Neutral, or Negative.

    Args:
        interaction_context: Description or context of the interaction to analyze.
    """
    llm = _get_llm()

    sentiment_prompt = f"""You are a sentiment analysis expert for pharmaceutical HCP interactions.

Analyze the following interaction context and classify the HCP's sentiment.

Context: {interaction_context}

Return ONLY a JSON object:
{{
    "sentiment": "Positive" or "Neutral" or "Negative",
    "confidence": "High" or "Medium" or "Low",
    "reasoning": "Brief explanation"
}}"""

    response = llm.invoke(sentiment_prompt)
    raw = response.content.strip()

    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()

    try:
        data = json.loads(raw)
        return json.dumps(data)
    except json.JSONDecodeError:
        return json.dumps({"sentiment": "Neutral", "confidence": "Low", "reasoning": raw})


@tool
def generate_follow_ups_tool(outcomes: str, interaction_context: str) -> str:
    """Generate actionable follow-up task suggestions from interaction outcomes.

    Analyzes the outcomes and overall interaction context to suggest
    specific, actionable follow-up tasks for the CRM user.

    Args:
        outcomes: The outcomes/agreements from the interaction.
        interaction_context: Additional context about the interaction.
    """
    llm = _get_llm()

    followup_prompt = f"""You are a pharmaceutical sales AI assistant. Based on the interaction outcomes and context,
suggest 3-5 specific, actionable follow-up tasks.

Outcomes: {outcomes}
Context: {interaction_context}

Return ONLY a JSON array of strings, each being a follow-up task. Example:
["Schedule follow-up meeting in 2 weeks", "Send clinical trial data via email"]"""

    response = llm.invoke(followup_prompt)
    raw = response.content.strip()

    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()

    try:
        data = json.loads(raw)
        if isinstance(data, list):
            return json.dumps(data)
        return json.dumps([raw])
    except json.JSONDecodeError:
        # Try to split by newlines as fallback
        lines = [line.strip().lstrip("•-*0123456789. ") for line in raw.split("\n") if line.strip()]
        return json.dumps(lines if lines else [raw])


# Export all tools as a list
ALL_TOOLS = [
    log_interaction_tool,
    edit_interaction_tool,
    summarize_voice_note_tool,
    infer_sentiment_tool,
    generate_follow_ups_tool,
]
