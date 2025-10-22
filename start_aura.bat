@echo off
echo ========================================
echo     🚀 AURA Full-Stack Startup
echo ========================================
echo.

echo Starting AURA backend and frontend servers...
echo.

echo 📋 Prerequisites Check:
echo - Python 3.8+ installed
echo - Node.js 16+ installed  
echo - All dependencies installed
echo.

echo 🔧 Starting Backend Server...
echo ⚡ Backend will run on: http://localhost:8000
echo 📚 API Documentation: http://localhost:8000/docs
echo.

start "AURA Backend" cmd /k "cd backend && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"

echo Waiting 5 seconds for backend to initialize...
timeout /t 5 /nobreak >nul

echo.
echo 🌐 Starting Frontend Server...
echo ⚡ Frontend will run on: http://localhost:3000
echo.

start "AURA Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo 🎉 Both servers are starting!
echo.
echo 📖 What's Available:
echo   ✅ Natural Language Task Creator
echo   ✅ Smart Calendar Integration
echo   ✅ Smart Reminders System  
echo   ✅ Productivity Heatmaps
echo   ✅ Task Orchestrator (AI-Powered)
echo   ✅ Predictive Analytics (ML)
echo   ✅ Advanced NLP (Conversational AI)
echo.
echo 🔗 Access Points:
echo   Frontend App: http://localhost:3000
echo   Backend API:  http://localhost:8000
echo   API Docs:     http://localhost:8000/docs
echo.
echo 🧪 To test integration:
echo   cd backend && python test_integration.py
echo.
echo Press any key to close this window...
pause >nul