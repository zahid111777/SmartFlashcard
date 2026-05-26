from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.deck import Deck
from models.concept_map import ConceptMap
from schemas.deck import ConceptMapResponse
from services.auth_service import get_current_user

router = APIRouter(prefix="/concept-map", tags=["Concept Map"])


@router.get("/{deck_id}", response_model=ConceptMapResponse)
def get_concept_map(deck_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    deck = db.query(Deck).filter(Deck.id == deck_id, Deck.user_id == user.id).first()
    if not deck:
        raise HTTPException(status_code=403, detail="Access denied")
    cm = db.query(ConceptMap).filter(ConceptMap.deck_id == deck_id).first()
    if not cm:
        raise HTTPException(status_code=404, detail="Concept map not found")
    return ConceptMapResponse(
        id=cm.id, deck_id=cm.deck_id,
        nodes=cm.nodes, edges=cm.edges,
        created_at=cm.created_at,
    )
