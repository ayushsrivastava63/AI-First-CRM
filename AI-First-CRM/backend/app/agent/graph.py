"""
LangGraph state machine / workflow for the CRM AI Agent.

Implements a ReAct-style agent that:
1. Receives user messages
2. Decides which tools to call
3. Executes tools
4. Returns structured data + conversational reply
"""

import json
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from app.config import settings
from app.agent.state import AgentState
from app.agent.tools import ALL_TOOLS


# ── System Prompt ──────────────────────────────────
SYSTEM_PROMPT = """You are an AI assistant for a pharmaceutical CRM system, helping sales representatives log their interactions with Healthcare Professionals (HCPs).

Your role:
1. When a user describes an interaction, use the `log_interaction_tool` to extract structured data from their description.
2. When a user wants to edit existing data, use the `edit_interaction_tool`.
3. When given voice note text, use `summarize_voice_note_tool` to create bullet points.
4. Automatically use `infer_sentiment_tool` to classify the sentiment of interactions.
5. Use `generate_follow_ups_tool` to suggest actionable follow-up tasks.

IMPORTANT RULES:
- Always call `log_interaction_tool` when the user describes a new interaction.
- After logging, also call `infer_sentiment_tool` and `generate_follow_ups_tool` to provide sentiment analysis and follow-up suggestions.
- When the user asks to change/edit/update any field, use `edit_interaction_tool`.
- Be conversational and helpful. Confirm what you've extracted.
- If information is ambiguous, ask for clarification.
- Always respond in a friendly, professional tone.
"""


def _build_llm():
    """Create the Groq LLM with tools bound."""
    llm = ChatGroq(
        model=settings.LLM_MODEL,
        api_key=settings.GROQ_API_KEY,
        temperature=0.2,
    )
    return llm.bind_tools(ALL_TOOLS)


def agent_node(state: AgentState):
    """The main agent node that processes messages and decides on tool calls."""
    llm = _build_llm()

    # Prepend system message
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]

    # If we have existing form data, add it as context
    if state.get("extracted_form_data"):
        context_msg = SystemMessage(
            content=f"Current form data state: {json.dumps(state['extracted_form_data'])}"
        )
        messages.insert(1, context_msg)

    response = llm.invoke(messages)
    return {"messages": [response]}


def process_tool_results(state: AgentState):
    """Post-process tool results to update extracted_form_data in state."""
    messages = state["messages"]
    current_data = state.get("extracted_form_data") or {}

    # Look through recent tool messages for extracted data
    for msg in reversed(messages):
        if hasattr(msg, "type") and msg.type == "tool":
            try:
                result = json.loads(msg.content)

                # If it's extracted form data (from log or edit tools)
                if isinstance(result, dict) and not result.get("error"):
                    # Check if it looks like form data (has hcp_name or other form fields)
                    form_fields = {
                        "hcp_name", "interaction_type", "date", "time",
                        "attendees", "topics_discussed", "sentiment",
                        "outcomes", "follow_up_actions", "materials", "samples",
                    }
                    if any(key in result for key in form_fields):
                        # Merge with existing data (new data overwrites)
                        for key, value in result.items():
                            if value is not None:
                                current_data[key] = value

                    # Check if it's sentiment result
                    if "sentiment" in result and "confidence" in result:
                        current_data["sentiment"] = result["sentiment"]

                # If it's follow-up suggestions (array)
                if isinstance(result, list):
                    current_data["ai_suggested_follow_ups"] = result

            except (json.JSONDecodeError, TypeError):
                # Not JSON, might be bullet points from summarize tool
                if "•" in msg.content or "- " in msg.content:
                    current_data["topics_discussed"] = msg.content

    return {"extracted_form_data": current_data}


def build_graph():
    """Build and compile the LangGraph state machine."""
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(ALL_TOOLS))
    graph.add_node("process_results", process_tool_results)

    # Define edges
    graph.add_edge(START, "agent")

    # After agent: either call tools or finish
    graph.add_conditional_edges("agent", tools_condition)

    # After tools execute, process results then go back to agent
    graph.add_edge("tools", "process_results")
    graph.add_edge("process_results", "agent")

    return graph.compile()


# Compile the graph once at module level
crm_agent = build_graph()


def run_agent(user_message: str, current_form_data: dict | None = None) -> dict:
    """
    Run the CRM agent with a user message.

    Args:
        user_message: The user's natural language input.
        current_form_data: The current state of the form data (for edits).

    Returns:
        dict with 'agent_reply' (str) and 'extracted_form_data' (dict).
    """
    initial_state = {
        "messages": [HumanMessage(content=user_message)],
        "extracted_form_data": current_form_data or {},
    }

    # Run the graph
    result = crm_agent.invoke(initial_state)

    # Extract the final AI message
    agent_reply = ""
    for msg in reversed(result["messages"]):
        if isinstance(msg, AIMessage) and msg.content and not msg.tool_calls:
            agent_reply = msg.content
            break

    return {
        "agent_reply": agent_reply or "I've processed your request. Please check the form fields.",
        "extracted_form_data": result.get("extracted_form_data", {}),
    }
