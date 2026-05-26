from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from database import init_db
from routers import auth, documents, decks, flashcards, quiz, study, concept_map, analytics
import os

load_dotenv()

app = FastAPI(title="Smart Flashcard Generator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(decks.router)
app.include_router(flashcards.router)
app.include_router(quiz.router)
app.include_router(study.router)
app.include_router(concept_map.router)
app.include_router(analytics.router)


@app.on_event("startup")
def startup():
    os.makedirs("uploads", exist_ok=True)
    init_db()


@app.get("/")
def root():
    return {"message": "Smart Flashcard Generator API", "version": "1.0.0"}
