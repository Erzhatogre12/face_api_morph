#!/bin/bash

# Setup virtual environment for Face Morph API

echo "🚀 Setting up virtual environment for Face Morph API..."

# Install system dependencies for PostgreSQL and face recognition
echo "📦 Installing system dependencies..."

# Detect OS and install dependencies
if command -v dnf &> /dev/null; then
    # Fedora/RHEL/CentOS
    echo "Detected Fedora/RHEL system, installing dependencies with dnf..."
    sudo dnf install -y postgresql-devel python3-devel gcc cmake
elif command -v apt &> /dev/null; then
    # Ubuntu/Debian
    echo "Detected Ubuntu/Debian system, installing dependencies with apt..."
    sudo apt update
    sudo apt install -y libpq-dev python3-dev gcc cmake
elif command -v pacman &> /dev/null; then
    # Arch Linux
    echo "Detected Arch Linux system, installing dependencies with pacman..."
    sudo pacman -S --noconfirm postgresql-libs python gcc cmake
else
    echo "⚠️  Could not detect package manager. Please install PostgreSQL development headers manually:"
    echo "   - Fedora/RHEL: sudo dnf install postgresql-devel python3-devel gcc cmake"
    echo "   - Ubuntu/Debian: sudo apt install libpq-dev python3-dev gcc cmake"
    echo "   - Arch: sudo pacman -S postgresql-libs python gcc cmake"
fi

# Create virtual environment
echo "🐍 Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install requirements one by one to handle errors better
echo "📦 Installing Python dependencies..."

# Install core dependencies first
pip install fastapi uvicorn[standard] python-multipart python-dotenv werkzeug

# Install numpy and Pillow
pip install numpy Pillow

# Try to install psycopg2-binary
echo "🐘 Installing PostgreSQL adapter..."
if ! pip install psycopg2-binary; then
    echo "⚠️  psycopg2-binary failed, trying psycopg2..."
    pip install psycopg2
fi

# Install face-recognition (this might take a while)
echo "👤 Installing face recognition (this may take a few minutes)..."
pip install face-recognition

echo "✅ Virtual environment setup complete!"
echo ""
echo "To activate the virtual environment, run:"
echo "source venv/bin/activate"
echo ""
echo "To start the API server, run:"
echo "./start_server.sh"
echo ""
echo "API will be available at:"
echo "- Main API: http://localhost:8000"
echo "- Interactive docs: http://localhost:8000/api/docs"
echo "- Alternative docs: http://localhost:8000/api/redoc"