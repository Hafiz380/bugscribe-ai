#!/bin/bash
echo "Starting BugScribe AI Backend..."
pip install -r requirements.txt
cd backend
uvicorn main:app --reload --port 8000
