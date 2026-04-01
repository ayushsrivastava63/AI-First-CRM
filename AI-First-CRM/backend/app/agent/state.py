from typing import TypedDict, Annotated, Optional
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """LangGraph state for the CRM AI Agent.

    - messages: The chat history (managed by add_messages reducer).
    - extracted_form_data: JSON dict representing all UI form fields,
      accumulated across the conversation.
    """

    messages: Annotated[list, add_messages]
    extracted_form_data: Optional[dict]
