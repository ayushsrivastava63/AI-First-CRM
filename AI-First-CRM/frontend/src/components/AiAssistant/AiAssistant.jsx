import { useState, useRef, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import {
  setFormData,
  addChatMessage,
  setLoading,
  setAiSuggestedFollowUps,
} from '../../store/interactionSlice';
import { sendChatMessage } from '../../api/apiClient';
import './AiAssistant.css';

export default function AiAssistant() {
  const dispatch = useDispatch();
  const { chatMessages, isLoading } = useSelector((state) => state.interaction);
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }, [chatMessages]);

  const handleSend = async () => {
    const message = input.trim();
    if (!message || isLoading) return;

    // Add user message to chat
    dispatch(addChatMessage({ role: 'user', content: message }));
    setInput('');
    dispatch(setLoading(true));

    try {
      const response = await sendChatMessage(message);

      // Add AI reply to chat
      dispatch(
        addChatMessage({ role: 'assistant', content: response.agent_reply })
      );

      // 🪄 Magic: Dispatch extracted form data to Redux → auto-fills the form
      if (response.extracted_form_data) {
        dispatch(setFormData(response.extracted_form_data));

        // Set AI suggested follow-ups separately
        if (response.extracted_form_data.ai_suggested_follow_ups) {
          dispatch(
            setAiSuggestedFollowUps(
              response.extracted_form_data.ai_suggested_follow_ups
            )
          );
        }
      }
    } catch (error) {
      dispatch(
        addChatMessage({
          role: 'assistant',
          content:
            '⚠️ Could not reach the AI server. Make sure the backend is running on port 8000.',
        })
      );
    } finally {
      dispatch(setLoading(false));
      inputRef.current?.focus({ preventScroll: true });
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="ai-assistant" id="ai-assistant-panel">
      {/* Header */}
      <div className="ai-header">
        <div className="ai-header-icon">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2z" />
            <path d="M12 16v-4" />
            <path d="M12 8h.01" />
          </svg>
        </div>
        <div>
          <h3>AI Assistant</h3>
          <p className="ai-subtitle">Log interaction via chat</p>
        </div>
      </div>

      {/* Messages */}
      <div className="ai-messages" id="chat-messages">
        {chatMessages.length === 0 && (
          <div className="ai-welcome-msg">
            <p>
              Log interaction details here (e.g., &ldquo;Met Dr. Smith,
              discussed Product X efficacy, positive sentiment, shared
              brochure&rdquo;) or ask for help.
            </p>
          </div>
        )}
        {chatMessages.map((msg, idx) => (
          <div
            key={idx}
            className={`ai-message ${msg.role === 'user' ? 'user-msg' : 'assistant-msg'}`}
          >
            {msg.role === 'assistant' && (
              <div className="msg-avatar">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2z" />
                  <circle cx="12" cy="10" r="3" />
                  <path d="M7 20.662V19a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v1.662" />
                </svg>
              </div>
            )}
            <div className="msg-content">
              <span className="msg-text">{msg.content}</span>
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="ai-message assistant-msg">
            <div className="msg-avatar">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2z" />
                <circle cx="12" cy="10" r="3" />
                <path d="M7 20.662V19a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v1.662" />
              </svg>
            </div>
            <div className="msg-content">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="ai-input-bar">
        <input
          ref={inputRef}
          type="text"
          placeholder="Describe Interaction..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={isLoading}
          id="chat-input"
        />
        <button
          onClick={handleSend}
          disabled={isLoading || !input.trim()}
          className="send-btn"
          id="chat-send-btn"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
            <path d="M12 19V5M5 12l7-7 7 7" />
          </svg>
          Log
        </button>
      </div>
    </div>
  );
}
