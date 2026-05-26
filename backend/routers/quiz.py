from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.deck import Deck
from models.quiz_question import QuizQuestion
from schemas.deck import QuizQuestionResponse, ShortAnswerSubmit, ShortAnswerResult
from services.auth_service import get_current_user
from services.groq_service import evaluate_short_answer

router = APIRouter(prefix="/quiz", tags=["Quiz"])


@router.get("/{deck_id}", response_model=list[QuizQuestionResponse])
def get_quiz(deck_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    deck = db.query(Deck).filter(Deck.id == deck_id, Deck.user_id == user.id).first()
    if not deck:
        raise HTTPException(status_code=403, detail="Access denied")
    return db.query(QuizQuestion).filter(QuizQuestion.deck_id == deck_id).all()


@router.post("/{deck_id}/evaluate/{question_id}", response_model=ShortAnswerResult)
def evaluate_answer(
    deck_id: int, question_id: int,
    data: ShortAnswerSubmit,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    deck = db.query(Deck).filter(Deck.id == deck_id, Deck.user_id == user.id).first()
    if not deck:
        raise HTTPException(status_code=403, detail="Access denied")
    question = db.query(QuizQuestion).filter(QuizQuestion.id == question_id, QuizQuestion.deck_id == deck_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    result = evaluate_short_answer(question.question_text, question.correct_answer, data.answer)
    return ShortAnswerResult(score=result.get("score", 0), feedback=result.get("feedback", ""))
