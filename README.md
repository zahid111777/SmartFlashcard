# Smart Flashcard Generator

AI-powered study tool that generates Anki-style flashcards, quizzes, and concept maps from uploaded documents.

## Tech Stack

- **Frontend:** Next.js 16 + Tailwind CSS + React Flow + Recharts
- **Backend:** FastAPI + SQLAlchemy + SQLite
- **AI:** Multi-LLM with fallback: Groq → OpenAI → Gemini → OpenRouter (free models)

## Quick Start

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Features

- Upload PDF, DOCX, PPTX, or TXT files
- AI generates 15-25 flashcards, 10 MCQs, 5 short answer, 5 true/false questions
- Interactive concept map visualization
- Flashcard study mode with spaced repetition tracking
- Quiz mode with auto-grading (MCQ, T/F) and AI-graded short answers
- Progress tracking with score charts and per-deck statistics
- JWT authentication with role-based access (student/admin)

## Multi-LLM Fallback

The system tries LLM providers in order. If one fails, it automatically falls back to the next:
1. **Groq** (llama-3.3-70b-versatile)
2. **OpenAI** (gpt-4o-mini)
3. **Gemini** (gemini-2.0-flash)
4. **OpenRouter** (cycles through multiple free models)

## Environment Variables

Copy `backend/.env` and `frontend/.env.local` and fill in your API keys.
