#!/bin/bash

echo "Starting Backend API..."
cd backend
# Activate virtual environment
source .venv/bin/activate
# Run backend on port 8000 in the background
uvicorn app.main:app --port 8000 --reload &
BACKEND_PID=$!
cd ..

# Wait a few seconds for the backend to start up
echo "Waiting for backend to be ready..."
sleep 3

# Check API Health
echo "Checking API Health (/health endpoint)..."
HEALTH_CHECK=$(curl -s http://127.0.0.1:8000/health)
if [[ $HEALTH_CHECK == *"ok"* ]]; then
    echo "✅ API is healthy: $HEALTH_CHECK"
    echo "🌐 Backend is running on: http://127.0.0.1:8000"
else
    echo "❌ API health check failed. Response: $HEALTH_CHECK"
fi

echo ""
echo "Starting Frontend App..."
cd frontend
# Run frontend on port 5173 in the background
npm run dev -- --port 5173 &
FRONTEND_PID=$!
cd ..

echo "🌐 Frontend is running on: http://localhost:5173"
echo "---------------------------------------------------------"
echo "Press Ctrl+C to stop both servers."

# Wait to keep the script running and catch Ctrl+C to terminate both servers
trap 'echo -e "\nStopping servers..."; kill $BACKEND_PID $FRONTEND_PID; exit 0' SIGINT SIGTERM
wait
