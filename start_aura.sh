#!/bin/bash

echo "========================================"
echo "     🚀 AURA Full-Stack Startup"
echo "========================================"
echo ""

echo "Starting AURA backend and frontend servers..."
echo ""

echo "📋 Prerequisites Check:"
echo "- Python 3.8+ installed"
echo "- Node.js 16+ installed"  
echo "- All dependencies installed"
echo ""

echo "🔧 Starting Backend Server..."
echo "⚡ Backend will run on: http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo ""

# Start backend in background
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

echo "Waiting 5 seconds for backend to initialize..."
sleep 5

echo ""
echo "🌐 Starting Frontend Server..."
echo "⚡ Frontend will run on: http://localhost:3000"
echo ""

# Start frontend in background
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "🎉 Both servers are running!"
echo ""
echo "📖 What's Available:"
echo "  ✅ Natural Language Task Creator"
echo "  ✅ Smart Calendar Integration"
echo "  ✅ Smart Reminders System"
echo "  ✅ Productivity Heatmaps"
echo "  ✅ Task Orchestrator (AI-Powered)"
echo "  ✅ Predictive Analytics (ML)"
echo "  ✅ Advanced NLP (Conversational AI)"
echo ""
echo "🔗 Access Points:"
echo "  Frontend App: http://localhost:3000"
echo "  Backend API:  http://localhost:8000"
echo "  API Docs:     http://localhost:8000/docs"
echo ""
echo "🧪 To test integration:"
echo "  cd backend && python test_integration.py"
echo ""
echo "Press Ctrl+C to stop both servers..."

# Wait for interrupt
trap "echo ''; echo 'Stopping servers...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT
wait