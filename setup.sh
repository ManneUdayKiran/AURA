#!/bin/bash

echo "🚀 Starting AURA Development Environment..."

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ first."
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.9+ first."
    exit 1
fi

# Setup Frontend
echo "📦 Setting up Frontend..."
cd frontend
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ Created frontend/.env file"
fi

if [ ! -d "node_modules" ]; then
    echo "📥 Installing frontend dependencies..."
    npm install
fi

# Setup Backend
echo "🐍 Setting up Backend..."
cd ../backend
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ Created backend/.env file"
fi

if [ ! -d "venv" ]; then
    echo "🔨 Creating Python virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate
echo "📥 Installing backend dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete! Now you can run:"
echo ""
echo "🖥️  Frontend: cd frontend && npm run dev"
echo "🔧 Backend:  cd backend && source venv/bin/activate && uvicorn main:app --reload"
echo ""
echo "🌐 Frontend will be at: http://localhost:3000"
echo "🔌 Backend will be at:  http://localhost:8000"
echo "📖 API docs will be at:  http://localhost:8000/docs"