#!/bin/bash
# Start the FastAPI application

# Install dependencies
pip install -r requirements.txt

# Start the application
uvicorn app.main:app --host 0.0.0.0 --port $PORT --reload