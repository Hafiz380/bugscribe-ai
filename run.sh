#!/bin/bash
echo "Starting BugScribe AI..."
cd backend && uvicorn main:app --reload --port 8000 & 
sleep 2
cd ../frontend && npm run dev
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:5173"
echo "API Docs: http://localhost:8000/docs"
