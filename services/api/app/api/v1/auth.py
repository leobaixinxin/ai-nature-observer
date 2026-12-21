from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.core.auth import require_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models import User
from app.schemas.auth import LoginRequest, RegisterRequest, UserRead
from app.services.auth import SESSION_COOKIE, SESSION_LIFETIME, AuthService

router = APIRouter(prefix="/auth", tags=["auth"])
service = AuthService()
DatabaseSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(require_user)]


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        max_age=int(SESSION_LIFETIME.total_seconds()),
        httponly=True,
        secure=get_settings().app_env == "production",
        samesite="strict",
        path="/",
    )


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, response: Response, session: DatabaseSession) -> UserRead:
    user, token = service.register(session, payload)
    set_session_cookie(response, token)
    return user


@router.post("/login", response_model=UserRead)
def login(payload: LoginRequest, response: Response, session: DatabaseSession) -> UserRead:
    user, token = service.login(session, payload)
    set_session_cookie(response, token)
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, response: Response, session: DatabaseSession) -> None:
    service.logout(session, request.cookies.get(SESSION_COOKIE))
    response.delete_cookie(key=SESSION_COOKIE, path="/")


@router.get("/me", response_model=UserRead)
def me(user: CurrentUser) -> UserRead:
    return user
