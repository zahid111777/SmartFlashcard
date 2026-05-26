from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.study_session import StudySession
from schemas.deck import StudySessionCreate, StudySessionResponse
from services.auth_service import get_current_user

router = APIRouter(prefix="/study", tags=["Study"])


@router.post("/session", response_model=StudySessionResponse, status_code=201)
def save_session(data: StudySessionCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    session = StudySession(
        user_id=user.id,
        deck_id=data.deck_id,
        session_type=data.session_type,
        total_attempted=data.total_attempted,
        total_correct=data.total_correct,
        score_percentage=data.score_percentage,
        duration_seconds=data.duration_seconds,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/history", response_model=list[StudySessionResponse])
def get_history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(StudySession).filter(
        StudySession.user_id == user.id
    ).order_by(StudySession.completed_at.desc()).all()
