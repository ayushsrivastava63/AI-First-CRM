import { createSlice } from '@reduxjs/toolkit';

const initialFormData = {
  hcp_name: '',
  interaction_type: 'Meeting',
  date: new Date().toISOString().split('T')[0],
  time: new Date().toTimeString().slice(0, 5),
  attendees: [],
  topics_discussed: '',
  sentiment: 'Neutral',
  outcomes: '',
  follow_up_actions: '',
  materials: [],
  samples: [],
  ai_suggested_follow_ups: [],
};

const interactionSlice = createSlice({
  name: 'interaction',
  initialState: {
    formData: { ...initialFormData },
    chatMessages: [],
    isLoading: false,
    savedInteractionId: null,
  },
  reducers: {
    // Merge AI-extracted data into form (the "magic" auto-fill)
    setFormData: (state, action) => {
      const data = action.payload;
      if (!data) return;
      Object.keys(data).forEach((key) => {
        if (data[key] !== null && data[key] !== undefined) {
          state.formData[key] = data[key];
        }
      });
    },

    // Manual field update from user typing in the form
    updateField: (state, action) => {
      const { field, value } = action.payload;
      state.formData[field] = value;
    },

    // Materials
    addMaterial: (state, action) => {
      if (action.payload && !state.formData.materials.includes(action.payload)) {
        state.formData.materials.push(action.payload);
      }
    },
    removeMaterial: (state, action) => {
      state.formData.materials = state.formData.materials.filter(
        (m) => m !== action.payload
      );
    },

    // Samples
    addSample: (state, action) => {
      if (action.payload && !state.formData.samples.includes(action.payload)) {
        state.formData.samples.push(action.payload);
      }
    },
    removeSample: (state, action) => {
      state.formData.samples = state.formData.samples.filter(
        (s) => s !== action.payload
      );
    },

    // AI Suggested Follow-ups
    setAiSuggestedFollowUps: (state, action) => {
      state.formData.ai_suggested_follow_ups = action.payload || [];
    },

    // Chat messages
    addChatMessage: (state, action) => {
      state.chatMessages.push(action.payload);
    },

    // Loading state
    setLoading: (state, action) => {
      state.isLoading = action.payload;
    },

    // After saving
    setSavedInteractionId: (state, action) => {
      state.savedInteractionId = action.payload;
    },

    // Reset everything
    resetForm: (state) => {
      state.formData = { ...initialFormData };
      state.chatMessages = [];
      state.isLoading = false;
      state.savedInteractionId = null;
    },
  },
});

export const {
  setFormData,
  updateField,
  addMaterial,
  removeMaterial,
  addSample,
  removeSample,
  setAiSuggestedFollowUps,
  addChatMessage,
  setLoading,
  setSavedInteractionId,
  resetForm,
} = interactionSlice.actions;

export default interactionSlice.reducer;
