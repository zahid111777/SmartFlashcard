from fastapi import HTTPException, status
from models.user import User


def require_role(user: User, role: str):
    if user.role != role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied. Required role: {role}"
        )


def require_admin(user: User):
    require_role(user, "admin")


def require_student(user: User):
    require_role(user, "student")
