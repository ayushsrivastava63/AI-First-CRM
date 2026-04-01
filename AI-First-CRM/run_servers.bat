@echo off
echo Starting AI-First CRM...

echo [1/2] Starting Backend FastAPI Server...
start cmd /k "cd backend && call venv\Scripts\activate.bat && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

echo [2/2] Starting Frontend Vite Server...
start cmd /k "cd frontend && npm run dev"

echo.
echo ========================================================
echo   Both servers are starting in separate windows!
echo   - Backend API: http://localhost:8000
echo   - Frontend UI: http://localhost:5173
echo.
echo   NOTE: Ensure your GROQ_API_KEY is set in backend/.env
echo ========================================================
echo.
pause
