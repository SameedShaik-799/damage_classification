@echo off
echo ==============================================
echo   Starting AI Cyclone Damage Assessment App
echo ==============================================

echo [1/2] Starting FastAPI Backend...
start cmd /k "venv\Scripts\activate & pip install -r requirements.txt & uvicorn api:app --reload --host 0.0.0.0 --port 8000"

echo [2/2] Starting React Frontend...
start cmd /k "cd frontend & npm run dev"

echo.
echo Both servers are starting in separate windows.
echo - Backend API will be at: http://localhost:8000
echo - Frontend UI will be at: http://localhost:5173
echo.
pause
