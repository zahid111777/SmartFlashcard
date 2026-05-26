from sqlalchemy.orm import Session
from models.study_session import StudySession
from models.deck import Deck
from models.flashcard import Flashcard
from sqlalchemy import func


def get_deck_stats(db: Session, user_id: int):
    decks = db.query(Deck).filter(Deck.user_id == user_id).all()
    stats = []
    for deck in decks:
        sessions = db.query(StudySession).filter(
            StudySession.deck_id == deck.id,
            StudySession.user_id == user_id
        ).order_by(StudySession.completed_at.desc()).all()
        avg_score = 0
        best_score = 0
        last_studied = None
        if sessions:
            scores = [s.score_percentage for s in sessions]
            avg_score = sum(scores) / len(scores)
            best_score = max(scores)
            last_studied = sessions[0].completed_at.isoformat() if sessions[0].completed_at else None
        stats.append({
            "deck_id": deck.id,
            "title": deck.title,
            "subject": deck.subject,
            "total_cards": deck.total_cards,
            "total_questions": deck.total_questions,
            "sessions_completed": len(sessions),
            "average_score": round(avg_score, 1),
            "best_score": round(best_score, 1),
            "last_studied": last_studied,
        })
    return stats


def get_card_stats(db: Session, deck_id: int):
    cards = db.query(Flashcard).filter(Flashcard.deck_id == deck_id).all()
    return [{
        "id": c.id,
        "front": c.front,
        "times_reviewed": c.times_reviewed,
        "times_correct": c.times_correct,
        "accuracy": round(c.times_correct / c.times_reviewed * 100, 1) if c.times_reviewed > 0 else 0,
        "difficulty": c.difficulty,
    } for c in cards]
