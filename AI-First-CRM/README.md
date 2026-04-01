# AI-First Customer Relationship Management (HCP Module)

An advanced "Log Interaction Screen" for an AI-First CRM explicitly designed for Healthcare Professionals (HCPs). Rather than manually filling out exhaustive meeting details, users simply interact with an AI Assistant in natural language. The AI agent extracts relevant entities, summarizes notes, infers sentiment, and automatically populates the form in real time.

## 🌟 Key Features
- **Magical Auto-Fill UI**: Features a two-column responsive layout. Type your meeting notes on the right-pane (AI Assistant Chat), and watch the form fill itself out on the left.
- **Natural Language Overrides**: Chat to modify already filled data (e.g., "Actually, change the meeting date to tomorrow").
- **Real-Time State Sync**: Seamless bridging between the React frontend, Redux state, and LangGraph-powered backend APIs.

## 🧠 LangGraph Architecture & Tools
The backbone of this application is an advanced AI agent using **LangGraph** with the **Groq API** (`gemma2-9b-it` / `llama-3.3-70b-versatile`). The agent orchestrates its capabilities using five core tools:

1. **`log_interaction_tool`**: Captures unstructured chat text and accurately maps identified entities (HCP Name, Date, Topics, Attendees, etc.) into a structured JSON to populate the DB.
2. **`edit_interaction_tool`**: Listens for corrective commands to intelligently modify the state of an existing logged interaction.
3. **`summarize_voice_note_tool`**: Takes raw transcriptions (voice notes or long text blocks) and converts them into precise, concise bullet points for the "Topics Discussed" field. 
4. **`infer_sentiment_tool`**: Analyzes the contextual language of the dialogue to autonomously classify interaction sentiment as *Positive, Neutral, or Negative*.
5. **`generate_follow_ups_tool`**: Reviews the established 'Outcomes' and proactively generates actionable follow-up tasks for the user.

## 🛠️ Tech Stack
### Frontend
- **Framework**: React.js with Vite
- **State Management**: Redux Toolkit for real-time form bindings.
- **Styling**: Vanilla CSS, Google Inter Font. 

### Backend
- **Framework**: Python with FastAPI (REST APIs for Chat and Entity Management)
- **Database**: SQLite (managed with SQLAlchemy ORM)
- **AI Framework**: LangGraph, Langchain-Groq
- **LLM Provider**: Groq

## 🚀 Getting Started

### Prerequisites
- Node.js (v18 or higher)
- Python (v3.10 or higher)
- A Groq API Key

### Installation

**1. Clone the repository**
```bash
git clone <your-repo-url>
cd AI-First-CRM
```

**2. Setup Backend Server**
```bash
cd backend
python -m venv venv

# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

pip install -r requirements.txt

# Create environment configuration
cp .env.example .env 
# Add your GROQ_API_KEY to the .env file

# Start the FastAPI Server 
uvicorn app.main:app --reload
```
*The backend API will run on http://localhost:8000. Interactive docs available at http://localhost:8000/docs*

**3. Setup Frontend Application**
```bash
cd frontend
npm install

# Start the Vite Dev Server
npm run dev
```
*The frontend will run on http://localhost:5173*

## 💡 Usage Example
Open the application and try pasting the following into the chat assistant:
> *"I just met with Dr. Smith today at 2 PM. We discussed the new cardiology drug trials, he seemed very happy about the early results! We gave him some brochures. Remind me to send him the phase 2 data next week."*

The LangGraph tools will automatically extract the entities, map the sentiment to *Positive*, summarize the drug trial discussion, set up a materials list with "brochures", and suggest a follow-up action!
