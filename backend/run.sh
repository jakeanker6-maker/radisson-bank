#!/bin/bash
# Script to run the Radisson Bank website server

echo "Starting Radisson Bank Website Server..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Generate routes if needed
if [ ! -f "routes.json" ]; then
    echo "Generating routes..."
    python generate_routes.py
fi

# Run the server
echo ""
echo "Starting server on http://localhost:8000"
echo "Press Ctrl+C to stop"
echo ""
python main.py
