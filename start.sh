#!/bin/bash
set -e

echo "🚀 Mobile Prompt Server - Quick Start"
echo "======================================"
echo ""

# Check if Flask is installed
if ! python3 -c "import flask" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
    echo "✅ Dependencies installed"
    echo ""
fi

# Get IP address
echo "🌐 Your IP addresses:"
if command -v hostname &> /dev/null; then
    hostname -I 2>/dev/null || ip addr show | grep "inet " | grep -v 127.0.0.1 | awk '{print $2}' | cut -d/ -f1
fi
echo ""

echo "📱 Access from your phone:"
echo "   http://YOUR_IP_ADDRESS:5000"
echo ""
echo "Example: http://192.168.1.100:5000"
echo ""
echo "🔥 Starting server..."
echo ""

python3 server.py
