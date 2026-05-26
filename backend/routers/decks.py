from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.document import Document
from models.deck import Deck
from models.flashcard import Flashcard
from models.quiz_question import QuizQuestion
from models.concept_map import ConceptMap
from schemas.deck import DeckResponse, DeckDetail, FlashcardResponse, QuizQuestionResponse, ConceptMapResponse
from services.auth_service import get_current_user
from services.groq_service import (
    generate_flashcards, generate_mcq, generate_short_answer,
    generate_true_false, generate_concept_map, llm_usage_log
)
import json

router = APIRouter(prefix="/decks", tags=["Decks"])


@router.post("/generate/{document_id}", response_model=DeckResponse, status_code=201)
def generate_deck(document_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id, Document.user_id == user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if not doc.extracted_text or not doc.extracted_text.strip():
        raise HTTPException(status_code=400, detail="Document has no extracted text")

    existing = db.query(Deck).filter(
        Deck.document_id == document_id,
        Deck.generation_status == "generating"
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Generation already running for this document")

    deck = Deck(
        user_id=user.id,
        document_id=document_id,
        title=doc.title,
        subject=doc.title,
        generation_status="generating",
    )
    db.add(deck)
    db.commit()
    db.refresh(deck)

    try:
        # Clear the usage log before generation
        llm_usage_log.clear()

        # Call 1: Flashcards
        flashcard_data = generate_flashcards(doc.extracted_text)
        for fc in flashcard_data:
            card = Flashcard(
                deck_id=deck.id,
                front=fc.get("front", ""),
                back=fc.get("back", ""),
                difficulty=fc.get("difficulty", "medium"),
            )
            db.add(card)

        # Call 2: MCQ
        mcq_data = generate_mcq(doc.extracted_text)
        for q in mcq_data:
            qq = QuizQuestion(
                deck_id=deck.id,
                question_text=q.get("question_text", ""),
                question_type="mcq",
                option_a=q.get("option_a"),
                option_b=q.get("option_b"),
                option_c=q.get("option_c"),
                option_d=q.get("option_d"),
                correct_answer=q.get("correct_answer", ""),
                explanation=q.get("explanation"),
            )
            db.add(qq)

        # Call 3: Short Answer
        sa_data = generate_short_answer(doc.extracted_text)
        for q in sa_data:
            qq = QuizQuestion(
                deck_id=deck.id,
                question_text=q.get("question_text", ""),
                question_type="short_answer",
                correct_answer=q.get("correct_answer", ""),
                explanation=q.get("explanation"),
            )
            db.add(qq)

        # Call 4: True/False
        tf_data = generate_true_false(doc.extracted_text)
        for q in tf_data:
            qq = QuizQuestion(
                deck_id=deck.id,
                question_text=q.get("question_text", ""),
                question_type="true_false",
                correct_answer=q.get("correct_answer", ""),
                explanation=q.get("explanation"),
            )
            db.add(qq)

        # Call 5: Concept Map
        cm_data = generate_concept_map(doc.extracted_text)
        cm = ConceptMap(deck_id=deck.id)
        cm.nodes = cm_data.get("nodes", [])
        cm.edges = cm_data.get("edges", [])
        db.add(cm)

        deck.total_cards = len(flashcard_data)
        deck.total_questions = len(mcq_data) + len(sa_data) + len(tf_data)
        deck.generation_status = "completed"
        deck.llm_log_json = json.dumps(llm_usage_log)
        db.commit()
        db.refresh(deck)
        return _deck_to_response(deck)

    except Exception as e:
        deck.llm_log_json = json.dumps(llm_usage_log) if llm_usage_log else None
        deck.generation_status = "failed"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


def _parse_llm_log(deck):
    if deck.llm_log_json:
        try:
            return json.loads(deck.llm_log_json)
        except (json.JSONDecodeError, TypeError):
            pass
    return None


def _deck_to_response(deck):
    return DeckResponse(
        id=deck.id, user_id=deck.user_id, document_id=deck.document_id,
        title=deck.title, subject=deck.subject, total_cards=deck.total_cards,
        total_questions=deck.total_questions, is_favorite=deck.is_favorite,
        generation_status=deck.generation_status, created_at=deck.created_at,
        llm_log=_parse_llm_log(deck),
    )


@router.get("", response_model=list[DeckResponse])
def list_decks(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    decks = db.query(Deck).filter(Deck.user_id == user.id).order_by(Deck.created_at.desc()).all()
    return [_deck_to_response(d) for d in decks]


@router.get("/{deck_id}", response_model=DeckDetail)
def get_deck(deck_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    deck = db.query(Deck).filter(Deck.id == deck_id, Deck.user_id == user.id).first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")

    flashcards = [FlashcardResponse.model_validate(f) for f in deck.flashcards]
    questions = [QuizQuestionResponse.model_validate(q) for q in deck.quiz_questions]
    cm = None
    if deck.concept_map:
        cm = ConceptMapResponse(
            id=deck.concept_map.id,
            deck_id=deck.concept_map.deck_id,
            nodes=deck.concept_map.nodes,
            edges=deck.concept_map.edges,
            created_at=deck.concept_map.created_at,
        )

    return DeckDetail(
        id=deck.id, user_id=deck.user_id, document_id=deck.document_id,
        title=deck.title, subject=deck.subject, total_cards=deck.total_cards,
        total_questions=deck.total_questions, is_favorite=deck.is_favorite,
        generation_status=deck.generation_status, created_at=deck.created_at,
        flashcards=flashcards, quiz_questions=questions, concept_map=cm,
        llm_log=_parse_llm_log(deck),
    )


@router.put("/{deck_id}/favorite", response_model=DeckResponse)
def toggle_favorite(deck_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    deck = db.query(Deck).filter(Deck.id == deck_id, Deck.user_id == user.id).first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")
    deck.is_favorite = not deck.is_favorite
    db.commit()
    db.refresh(deck)
    return _deck_to_response(deck)
