#!/bin/bash

# Startup script for Tesseract UK Backend

echo "🚀 Starting Tesseract UK Backend..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "📝 Creating .env from env.example..."
    cp env.example .env
    echo "✅ Please update .env with your database credentials and secret key"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Run migrations
echo "🗄️  Running database migrations..."
alembic upgrade head

# Start the server
echo "🌟 Starting FastAPI server..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

