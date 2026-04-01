const API_BASE = 'http://localhost:8000/api';

const defaultHeaders = {
  'Content-Type': 'application/json',
};

async function fetchWrapper(endpoint, options = {}) {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: { ...defaultHeaders, ...options.headers },
  });
  
  if (!response.ok) {
    const error = new Error(`HTTP error! status: ${response.status}`);
    error.response = response;
    throw error;
  }
  
  return response.json();
}

/**
 * Send a chat message to the AI agent.
 * Returns { agent_reply, extracted_form_data }
 */
export const sendChatMessage = async (message) => {
  return await fetchWrapper('/chat', {
    method: 'POST',
    body: JSON.stringify({ message }),
  });
};

/**
 * Save the finalized interaction to the database.
 */
export const saveInteraction = async (interactionData) => {
  return await fetchWrapper('/interactions', {
    method: 'POST',
    body: JSON.stringify(interactionData),
  });
};

/**
 * Fetch a saved interaction by ID.
 */
export const fetchInteraction = async (id) => {
  return await fetchWrapper(`/interactions/${id}`);
};

/**
 * Reset the backend chat session.
 */
export const resetChatSession = async () => {
  return await fetchWrapper('/chat/reset', {
    method: 'POST',
  });
};

export default { fetchWrapper };
