#!/bin/bash

# MAIstro Quick-Start Script
# This script sets up and runs MAIstro for development or deployment

set -e

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                    🎵 MAIstro QuickStart                      ║"
echo "║           AI-Powered Music Practice Assistant               ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# Detect OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="mac"
else
    echo "❌ Unsupported OS: $OSTYPE"
    exit 1
fi

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Install from https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose not found. Install from https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✓ Docker and Docker Compose found"
echo ""

# Ask user for deployment type
echo "How would you like to run MAIstro?"
echo "  1) Docker Compose (Recommended)"
echo "  2) Local Development (Python + Node)"
echo "  3) Raspberry Pi (Edge deployment)"
echo ""
read -p "Enter choice (1-3): " CHOICE

case $CHOICE in
  1)
    echo ""
    echo "🚀 Starting Docker Compose..."
    docker-compose up -d --build
    
    echo ""
    echo "⏳ Waiting for services to start (30s)..."
    sleep 30
    
    echo ""
    echo "✅ MAIstro is running!"
    echo ""
    echo "   Frontend:  http://localhost:3000"
    echo "   Backend:   http://localhost:8000"
    echo "   Health:    http://localhost:8000/health"
    echo ""
    echo "📊 View logs:"
    echo "   docker-compose logs -f          # All services"
    echo "   docker-compose logs -f backend  # Backend only"
    echo ""
    echo "🛑 To stop:"
    echo "   docker-compose down"
    ;;
  
  2)
    echo ""
    echo "📦 Installing dependencies..."
    
    # Backend
    echo ""
    echo "→ Setting up backend..."
    cd backend
    if [ ! -d "venv" ]; then
      python3 -m venv venv
    fi
    source venv/bin/activate
    pip install -q -r requirements.txt
    cd ..
    
    # Frontend
    echo "→ Setting up frontend..."
    cd frontend
    npm install -q
    cd ..
    
    echo ""
    echo "✓ Dependencies installed"
    echo ""
    echo "🚀 Starting services in the background..."
    echo ""
    
    # Start backend
    cd backend
    source venv/bin/activate
    python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000 > /tmp/maistro-backend.log 2>&1 &
    BACKEND_PID=$!
    cd ..
    
    echo "✓ Backend started (PID $BACKEND_PID)"
    
    # Start frontend
    cd frontend
    npm run dev > /tmp/maistro-frontend.log 2>&1 &
    FRONTEND_PID=$!
    cd ..
    
    echo "✓ Frontend started (PID $FRONTEND_PID)"
    echo ""
    
    # Wait for services
    sleep 5
    
    echo "✅ MAIstro is running!"
    echo ""
    echo "   Frontend:  http://localhost:5173"
    echo "   Backend:   http://localhost:8000"
    echo ""
    echo "📊 View logs:"
    echo "   tail -f /tmp/maistro-backend.log"
    echo "   tail -f /tmp/maistro-frontend.log"
    echo ""
    echo "🛑 To stop:"
    echo "   kill $BACKEND_PID $FRONTEND_PID"
    ;;
  
  3)
    echo ""
    echo "🥧 Raspberry Pi Setup"
    echo ""
    read -p "Is this script running ON a Raspberry Pi? (y/n) " ON_PI
    
    if [ "$ON_PI" != "y" ] && [ "$ON_PI" != "Y" ]; then
      echo "❌ This option should be run directly on the Pi"
      exit 1
    fi
    
    echo ""
    echo "→ Checking for Docker..."
    if ! command -v docker &> /dev/null; then
      echo "Installing Docker..."
      curl -sSL https://get.docker.com | sh
      sudo usermod -aG docker pi
      echo "✓ Docker installed"
    else
      echo "✓ Docker already installed"
    fi
    
    echo ""
    echo "→ Pulling latest MAIstro image..."
    docker-compose pull
    
    echo ""
    echo "→ Starting services..."
    docker-compose up -d
    
    sleep 15
    
    echo ""
    echo "✅ MAIstro is running on Raspberry Pi!"
    echo ""
    echo "   Access:  http://raspberrypi.local:3000"
    echo "   Backend: http://raspberrypi.local:8000"
    echo ""
    echo "📊 View logs:"
    echo "   docker-compose logs -f"
    echo ""
    echo "For hardware setup guide, see docs/HARDWARE_GUIDE.md"
    ;;
  
  *)
    echo "❌ Invalid choice"
    exit 1
    ;;
esac

echo ""
echo "For more information, see README.md and docs/"
echo ""
