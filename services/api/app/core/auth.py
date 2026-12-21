from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import User
from app.services.auth import SESSION_COOKIE, AuthService

DatabaseSession = Annotated[Session, Depends(get_db)]
auth_service = AuthService()


def require_user(request: Request, session: DatabaseSession) -> User:
    return auth_service.current_user(session, request.cookies.get(SESSION_COOKIE))
