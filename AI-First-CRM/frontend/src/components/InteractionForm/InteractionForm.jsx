import { useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import {
  updateField,
  addMaterial,
  removeMaterial,
  addSample,
  removeSample,
  setSavedInteractionId,
  resetForm,
} from '../../store/interactionSlice';
import { saveInteraction, resetChatSession } from '../../api/apiClient';
import './InteractionForm.css';

export default function InteractionForm() {
  const dispatch = useDispatch();
  const { formData, savedInteractionId, isLoading } = useSelector(
    (state) => state.interaction
  );
  const [materialInput, setMaterialInput] = useState('');
  const [sampleInput, setSampleInput] = useState('');
  const [saving, setSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  const handleChange = (field) => (e) => {
    dispatch(updateField({ field, value: e.target.value }));
  };

  const handleAddMaterial = () => {
    if (materialInput.trim()) {
      dispatch(addMaterial(materialInput.trim()));
      setMaterialInput('');
    }
  };

  const handleAddSample = () => {
    if (sampleInput.trim()) {
      dispatch(addSample(sampleInput.trim()));
      setSampleInput('');
    }
  };

  const handleSave = async () => {
    if (!formData.hcp_name) {
      alert('Please enter an HCP name before saving.');
      return;
    }
    setSaving(true);
    try {
      const result = await saveInteraction(formData);
      dispatch(setSavedInteractionId(result.id));
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 4000);
    } catch (error) {
      alert('Failed to save interaction. Make sure the backend is running.');
    } finally {
      setSaving(false);
    }
  };

  const handleReset = async () => {
    dispatch(resetForm());
    try {
      await resetChatSession();
    } catch {
      // ignore
    }
  };

  const sentimentOptions = [
    { value: 'Positive', emoji: '😊', color: '#10b981' },
    { value: 'Neutral', emoji: '😐', color: '#f59e0b' },
    { value: 'Negative', emoji: '😞', color: '#ef4444' },
  ];

  return (
    <div className="interaction-form" id="interaction-form-panel">
      {/* Header */}
      <div className="form-header">
        <h2>Interaction Details</h2>
        <div className="form-header-actions">
          {savedInteractionId && (
            <span className="saved-badge">
              ✓ Saved #{savedInteractionId}
            </span>
          )}
          <button onClick={handleReset} className="reset-btn" id="reset-form-btn">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M3 12a9 9 0 1 1 3 6.735" />
              <path d="M3 16V12h4" />
            </svg>
            New
          </button>
        </div>
      </div>

      <div className="form-body">
        {/* Row: HCP Name + Interaction Type */}
        <div className="form-row">
          <div className="form-group flex-2">
            <label htmlFor="hcp-name">HCP Name</label>
            <input
              type="text"
              id="hcp-name"
              placeholder="Search or select HCP..."
              value={formData.hcp_name}
              onChange={handleChange('hcp_name')}
              className={formData.hcp_name ? 'has-value' : ''}
            />
          </div>
          <div className="form-group flex-1">
            <label htmlFor="interaction-type">Interaction Type</label>
            <select
              id="interaction-type"
              value={formData.interaction_type}
              onChange={handleChange('interaction_type')}
            >
              <option value="Meeting">Meeting</option>
              <option value="Call">Call</option>
              <option value="Email">Email</option>
              <option value="Video Conference">Video Conference</option>
            </select>
          </div>
        </div>

        {/* Row: Date + Time */}
        <div className="form-row">
          <div className="form-group">
            <label htmlFor="date-field">Date</label>
            <input
              type="date"
              id="date-field"
              value={formData.date}
              onChange={handleChange('date')}
            />
          </div>
          <div className="form-group">
            <label htmlFor="time-field">Time</label>
            <input
              type="time"
              id="time-field"
              value={formData.time}
              onChange={handleChange('time')}
            />
          </div>
        </div>

        {/* Attendees */}
        <div className="form-group">
          <label htmlFor="attendees">Attendees</label>
          <input
            type="text"
            id="attendees"
            placeholder="Enter names or search..."
            value={
              Array.isArray(formData.attendees)
                ? formData.attendees.join(', ')
                : formData.attendees
            }
            onChange={(e) =>
              dispatch(
                updateField({
                  field: 'attendees',
                  value: e.target.value.split(',').map((s) => s.trim()).filter(Boolean),
                })
              )
            }
            className={formData.attendees?.length > 0 ? 'has-value' : ''}
          />
        </div>

        {/* Topics Discussed */}
        <div className="form-group">
          <label htmlFor="topics">Topics Discussed</label>
          <textarea
            id="topics"
            placeholder="Enter key discussion points..."
            value={formData.topics_discussed}
            onChange={handleChange('topics_discussed')}
            rows={3}
            className={formData.topics_discussed ? 'has-value' : ''}
          />
          <button className="voice-btn" type="button" disabled>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z" />
              <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
              <line x1="12" y1="19" x2="12" y2="22" />
            </svg>
            Summarize from Voice Note (Requires Consent)
          </button>
        </div>

        {/* Materials Shared */}
        <div className="form-group">
          <label>Materials Shared / Samples Distributed</label>

          <div className="tags-section">
            <div className="tags-header">
              <span className="tags-title">Materials Shared</span>
              <div className="tag-input-row">
                <input
                  type="text"
                  placeholder="Material name..."
                  value={materialInput}
                  onChange={(e) => setMaterialInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && handleAddMaterial()}
                  id="material-input"
                />
                <button onClick={handleAddMaterial} className="tag-add-btn" id="add-material-btn">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                    <circle cx="11" cy="11" r="8" />
                    <line x1="21" y1="21" x2="16.65" y2="16.65" />
                  </svg>
                  Search/Add
                </button>
              </div>
            </div>
            <div className="tags-list">
              {formData.materials.length === 0 ? (
                <span className="no-tags">No materials added</span>
              ) : (
                formData.materials.map((mat, idx) => (
                  <span key={idx} className="tag material-tag">
                    {mat}
                    <button
                      onClick={() => dispatch(removeMaterial(mat))}
                      className="tag-remove"
                    >
                      ×
                    </button>
                  </span>
                ))
              )}
            </div>
          </div>

          <div className="tags-section">
            <div className="tags-header">
              <span className="tags-title">Samples Distributed</span>
              <div className="tag-input-row">
                <input
                  type="text"
                  placeholder="Sample name..."
                  value={sampleInput}
                  onChange={(e) => setSampleInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && handleAddSample()}
                  id="sample-input"
                />
                <button onClick={handleAddSample} className="tag-add-btn" id="add-sample-btn">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                    <path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z" />
                  </svg>
                  Add Sample
                </button>
              </div>
            </div>
            <div className="tags-list">
              {formData.samples.length === 0 ? (
                <span className="no-tags">No samples added</span>
              ) : (
                formData.samples.map((smp, idx) => (
                  <span key={idx} className="tag sample-tag">
                    {smp}
                    <button
                      onClick={() => dispatch(removeSample(smp))}
                      className="tag-remove"
                    >
                      ×
                    </button>
                  </span>
                ))
              )}
            </div>
          </div>
        </div>

        {/* Sentiment */}
        <div className="form-group">
          <label>Observed/Inferred HCP Sentiment</label>
          <div className="sentiment-row">
            {sentimentOptions.map((opt) => (
              <label
                key={opt.value}
                className={`sentiment-option ${
                  formData.sentiment === opt.value ? 'selected' : ''
                }`}
                style={{
                  '--sentiment-color': opt.color,
                }}
              >
                <input
                  type="radio"
                  name="sentiment"
                  value={opt.value}
                  checked={formData.sentiment === opt.value}
                  onChange={handleChange('sentiment')}
                />
                <span className="sentiment-emoji">{opt.emoji}</span>
                <span className="sentiment-label">{opt.value}</span>
              </label>
            ))}
          </div>
        </div>

        {/* Outcomes */}
        <div className="form-group">
          <label htmlFor="outcomes">Outcomes</label>
          <textarea
            id="outcomes"
            placeholder="Key outcomes or agreements..."
            value={formData.outcomes}
            onChange={handleChange('outcomes')}
            rows={2}
            className={formData.outcomes ? 'has-value' : ''}
          />
        </div>

        {/* Follow-up Actions */}
        <div className="form-group">
          <label htmlFor="follow-ups">Follow-up Actions</label>
          <textarea
            id="follow-ups"
            placeholder="Enter next steps or tasks..."
            value={formData.follow_up_actions}
            onChange={handleChange('follow_up_actions')}
            rows={2}
            className={formData.follow_up_actions ? 'has-value' : ''}
          />
        </div>

        {/* AI Suggested Follow-ups */}
        {formData.ai_suggested_follow_ups?.length > 0 && (
          <div className="ai-followups-section" id="ai-suggested-followups">
            <label>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
              </svg>
              AI Suggested Follow-ups:
            </label>
            <ul>
              {formData.ai_suggested_follow_ups.map((item, idx) => (
                <li
                  key={idx}
                  onClick={() =>
                    dispatch(
                      updateField({
                        field: 'follow_up_actions',
                        value: formData.follow_up_actions
                          ? `${formData.follow_up_actions}\n• ${item}`
                          : `• ${item}`,
                      })
                    )
                  }
                >
                  <span className="followup-bullet">→</span>
                  {item}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Save Button */}
        <div className="form-actions">
          <button
            onClick={handleSave}
            disabled={saving || !formData.hcp_name}
            className={`save-btn ${saveSuccess ? 'success' : ''}`}
            id="save-interaction-btn"
          >
            {saving ? (
              <>
                <span className="spinner"></span>
                Saving...
              </>
            ) : saveSuccess ? (
              <>✓ Saved Successfully</>
            ) : (
              <>
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z" />
                  <polyline points="17 21 17 13 7 13 7 21" />
                  <polyline points="7 3 7 8 15 8" />
                </svg>
                Save Interaction
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
