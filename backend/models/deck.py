from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base
import json


class Deck(Base):
    __tablename__ = "decks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    title = Column(String(500), nullable=False)
    subject = Column(String(255), nullable=True)
    total_cards = Column(Integer, default=0)
    total_questions = Column(Integer, default=0)
    is_favorite = Column(Boolean, default=False)
    generation_status = Column(String(20), default="pending")
    llm_log_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="decks")
    document = relationship("Document", back_populates="decks")
    flashcards = relationship("Flashcard", back_populates="deck", cascade="all, delete-orphan")
    quiz_questions = relationship("QuizQuestion", back_populates="deck", cascade="all, delete-orphan")
    study_sessions = relationship("StudySession", back_populates="deck", cascade="all, delete-orphan")
    concept_map = relationship("ConceptMap", back_populates="deck", uselist=False, cascade="all, delete-orphan")
