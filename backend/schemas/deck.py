from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Any
import json


class FlashcardResponse(BaseModel):
    id: int
    deck_id: int
    front: str
    back: str
    difficulty: str
    times_reviewed: int
    times_correct: int
    last_reviewed_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class FlashcardReviewUpdate(BaseModel):
    correct: bool


class QuizQuestionResponse(BaseModel):
    id: int
    deck_id: int
    question_text: str
    question_type: str
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    correct_answer: str
    explanation: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ConceptMapResponse(BaseModel):
    id: int
    deck_id: int
    nodes: list
    edges: list
    created_at: datetime

    class Config:
        from_attributes = True


class DeckResponse(BaseModel):
    id: int
    user_id: int
    document_id: int
    title: str
    subject: Optional[str] = None
    total_cards: int
    total_questions: int
    is_favorite: bool
    generation_status: str
    llm_log: Optional[List[Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class DeckDetail(DeckResponse):
    flashcards: List[FlashcardResponse] = []
    quiz_questions: List[QuizQuestionResponse] = []
    concept_map: Optional[ConceptMapResponse] = None


class ShortAnswerSubmit(BaseModel):
    answer: str


class ShortAnswerResult(BaseModel):
    score: float
    feedback: str


class StudySessionCreate(BaseModel):
    deck_id: int
    session_type: str
    total_attempted: int
    total_correct: int
    score_percentage: float
    duration_seconds: int


class StudySessionResponse(BaseModel):
    id: int
    user_id: int
    deck_id: int
    session_type: str
    total_attempted: int
    total_correct: int
    score_percentage: float
    duration_seconds: int
    completed_at: datetime

    class Config:
        from_attributes = True
