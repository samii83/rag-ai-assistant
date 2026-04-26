#!/bin/bash

echo ""
echo "============================================"
echo "RAG Local - Document Q&A System"
echo "============================================"
echo ""
echo "Starting FastAPI Backend on port 8000..."

# Start backend
uvicorn app:app --reload &
BACKEND_PID=$!

sleep 3

echo "Starting Frontend Server on port 8001..."
# Start frontend
python -m http.server 8001 &
FRONTEND_PID=$!

sleep 2

echo ""
echo "============================================"
echo "Servers started!"
echo ""
echo "Backend:  http://localhost:8000"
echo "Frontend: http://localhost:8001"
echo "Docs:     http://localhost:8000/docs"
echo ""
echo "Opening frontend in browser..."
echo "============================================"
echo ""

# Open in browser
if command -v open &> /dev/null; then
    open http://localhost:8001
elif command -v xdg-open &> /dev/null; then
    xdg-open http://localhost:8001
fi

# Keep script running
wait $BACKEND_PID $FRONTEND_PID

# Cleanup on exit
trap "kill $BACKEND_PID $FRONTEND_PID" EXIT
