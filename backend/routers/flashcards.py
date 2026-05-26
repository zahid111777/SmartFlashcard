from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.flashcard import Flashcard
from models.deck import Deck
from schemas.deck import FlashcardResponse, FlashcardReviewUpdate
from services.auth_service import get_current_user
from datetime import datetime, timezone

router = APIRouter(prefix="/flashcards", tags=["Flashcards"])


@router.get("/{deck_id}", response_model=list[FlashcardResponse])
def get_flashcards(deck_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    deck = db.query(Deck).filter(Deck.id == deck_id, Deck.user_id == user.id).first()
    if not deck:
        raise HTTPException(status_code=403, detail="Access denied")
    cards = db.query(Flashcard).filter(Flashcard.deck_id == deck_id).all()
    return cards


@router.put("/{card_id}/review", response_model=FlashcardResponse)
def review_flashcard(card_id: int, data: FlashcardReviewUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    card = db.query(Flashcard).filter(Flashcard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Flashcard not found")
    deck = db.query(Deck).filter(Deck.id == card.deck_id, Deck.user_id == user.id).first()
    if not deck:
        raise HTTPException(status_code=403, detail="Access denied")
    card.times_reviewed += 1
    if data.correct:
        card.times_correct += 1
    card.last_reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(card)
    return card
