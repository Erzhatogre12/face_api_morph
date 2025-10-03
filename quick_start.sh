#!/bin/bash

echo "🚀 Face Morph API - Quick Start Setup"
echo "===================================="

# Step 1: Setup Database
echo ""
echo "📊 Step 1: Setting up database..."
python setup_database.py

if [ $? -ne 0 ]; then
    echo "❌ Database setup failed. Please check your PostgreSQL connection."
    exit 1
fi

# Step 2: Setup Virtual Environment
echo ""
echo "🐍 Step 2: Setting up virtual environment..."
./setup_venv.sh

if [ $? -ne 0 ]; then
    echo "❌ Virtual environment setup failed."
    exit 1
fi

# Step 3: Migrate Photos
echo ""
echo "📸 Step 3: Migrating hero photos to database..."
source venv/bin/activate
python migrate_photos_to_db.py

# Step 4: Start Server
echo ""
echo "🌟 Step 4: Starting API server..."
echo "Press Ctrl+C to stop the server"
echo ""
./start_server.sh