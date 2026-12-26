# Grand Azure voice receptionist (fictional demo)

Status: Phase 1 (foundation). No voice conversation yet.

Needs Python 3.10+ and Node 22.12+.

## Backend
    cd backend
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # Windows: copy .env.example .env
    # paste your key after GEMINI_API_KEY= in backend/.env
    python -m scripts.check_gemini
    uvicorn app.main:app --reload --port 8000

## Frontend (second terminal)
    cd frontend
    npm install
    npm run dev                      # open http://localhost:5173
