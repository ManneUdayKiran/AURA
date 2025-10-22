@echo off
echo 🚀 Starting AURA Development Environment...

REM Check if Node.js is installed
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Node.js is not installed. Please install Node.js 18+ first.
    pause
    exit /b 1
)

REM Check if Python is installed
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Python is not installed. Please install Python 3.9+ first.
    pause
    exit /b 1
)

REM Setup Frontend
echo 📦 Setting up Frontend...
cd frontend
if not exist ".env" (
    copy .env.example .env
    echo ✅ Created frontend/.env file
)

if not exist "node_modules" (
    echo 📥 Installing frontend dependencies...
    npm install
)

REM Setup Backend
echo 🐍 Setting up Backend...
cd ..\backend
if not exist ".env" (
    copy .env.example .env
    echo ✅ Created backend/.env file
)

if not exist "venv" (
    echo 🔨 Creating Python virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat
echo 📥 Installing backend dependencies...
pip install -r requirements.txt

echo.
echo ✅ Setup complete! Now you can run:
echo.
echo 🖥️  Frontend: cd frontend ^&^& npm run dev
echo 🔧 Backend:  cd backend ^&^& venv\Scripts\activate ^&^& uvicorn main:app --reload
echo.
echo 🌐 Frontend will be at: http://localhost:3000
echo 🔌 Backend will be at:  http://localhost:8000
echo 📖 API docs will be at:  http://localhost:8000/docs

pause