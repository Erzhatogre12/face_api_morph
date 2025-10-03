#!/bin/bash

# Simple setup without system dependencies (for Docker or pre-configured systems)

echo "🚀 Simple Face Morph API Setup..."

# Create virtual environment
echo "🐍 Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install dependencies with fallbacks
echo "📦 Installing dependencies..."

# Core FastAPI dependencies
pip install fastapi "uvicorn[standard]" python-multipart python-dotenv werkzeug

# Data processing
pip install numpy Pillow

# Database - try different options
echo "🐘 Installing database connector..."
if pip install psycopg2-binary; then
    echo "✅ psycopg2-binary installed successfully"
elif pip install psycopg2; then
    echo "✅ psycopg2 installed successfully"
else
    echo "❌ Failed to install PostgreSQL connector"
    echo "Please install manually: pip install psycopg2-binary"
fi

# Face recognition - try different approaches
echo "👤 Installing face recognition..."
if pip install face-recognition; then
    echo "✅ face-recognition installed successfully"
else
    echo "⚠️  face-recognition failed, trying alternative approach..."
    pip install dlib
    pip install face-recognition
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "If you encountered errors, try:"
echo "1. Install system dependencies manually"
echo "2. Use Docker instead"
echo "3. Install missing packages individually"