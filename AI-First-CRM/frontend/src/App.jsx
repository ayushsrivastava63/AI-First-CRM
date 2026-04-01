import InteractionForm from './components/InteractionForm/InteractionForm';
import AiAssistant from './components/AiAssistant/AiAssistant';
import './App.css';

function App() {
  return (
    <div className="app">
      {/* Top Bar */}
      <header className="app-topbar">
        <div className="topbar-brand">
          <div className="brand-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" />
              <circle cx="9" cy="7" r="4" />
              <path d="M22 21v-2a4 4 0 0 0-3-3.87" />
              <path d="M16 3.13a4 4 0 0 1 0 7.75" />
            </svg>
          </div>
          <div>
            <h1>Log HCP Interaction</h1>
            <p className="topbar-subtitle">AI-First CRM &middot; HCP Module</p>
          </div>
        </div>
        <div className="topbar-status">
          <span className="status-dot"></span>
          AI Agent Active
        </div>
      </header>

      {/* Main Content — Two Column Layout */}
      <main className="app-main">
        <div className="col-left">
          <InteractionForm />
        </div>
        <div className="col-right">
          <AiAssistant />
        </div>
      </main>
    </div>
  );
}

export default App;
