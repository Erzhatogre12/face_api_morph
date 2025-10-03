#!/bin/bash

# Start the Face Morph API server

echo "🚀 Starting Face Morph API server..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup_venv.sh first."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Start the server with uvicorn
echo "🌟 Starting server on http://localhost:8000"
echo "📚 API docs available at http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

uvicorn main:app --host 0.0.0.0 --port 8000 --reload