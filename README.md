# Grand Azure voice receptionist
A demo AI voice receptionist for Grand Azure, a fictional hotel and resort. The project aims to help guests with hotel enquiries through voice-based interactions using Google Gemini.

## Tech Stack

Python
FastAPI
React
Node.js
Google Gemini API

Requirements
Python 3.10+
Node.js 22.12+
npm

## Setup
## Backend
    cd backend
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env
    # paste your key after GEMINI_API_KEY= in backend/.env
    python -m scripts.check_gemini
    uvicorn app.main:app --reload --port 8000

## Frontend (second terminal)
    cd frontend
    npm install
    npm run dev                      
    # open http://localhost:5173
