from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from services.auth_service import get_current_user
from services.progress_service import get_deck_stats, get_card_stats
from middleware.role_guard import require_admin

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/progress")
def get_progress(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_deck_stats(db, user.id)


@router.get("/cards/{deck_id}")
def get_cards_analytics(deck_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_card_stats(db, deck_id)


@router.get("/admin/users")
def admin_list_users(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    require_admin(user)
    from models.user import User as UserModel
    users = db.query(UserModel).all()
    return [{"id": u.id, "full_name": u.full_name, "email": u.email, "role": u.role, "is_active": u.is_active, "created_at": u.created_at.isoformat() if u.created_at else None} for u in users]
