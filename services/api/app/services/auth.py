import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import AuthSession, User
from app.repositories.users import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest

SESSION_COOKIE = "ano_session"
SESSION_LIFETIME = timedelta(days=7)
PASSWORD_ITERATIONS = 600_000


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS)
    return f"pbkdf2_sha256${PASSWORD_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, iterations_text, salt_text, expected_text = encoded.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_text), int(iterations_text)
        )
        return hmac.compare_digest(digest, bytes.fromhex(expected_text))
    except (ValueError, TypeError):
        return False


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class AuthService:
    def __init__(self, repository: UserRepository | None = None) -> None:
        self.repository = repository or UserRepository()

    def register(self, session: Session, payload: RegisterRequest) -> tuple[User, str]:
        username = payload.username.lower()
        if self.repository.get_by_username(session, username):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Username already exists"
            )

        first_user = not self.repository.has_users(session)
        user = User(username=username, password_hash=hash_password(payload.password))
        try:
            self.repository.add(session, user)
            if first_user and get_settings().app_env == "development":
                self.repository.claim_legacy_plants(session, user.id)
            token = self._create_session(session, user)
            session.commit()
        except IntegrityError as exc:
            session.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Username already exists"
            ) from exc
        session.refresh(user)
        return user, token

    def login(self, session: Session, payload: LoginRequest) -> tuple[User, str]:
        user = self.repository.get_by_username(session, payload.username.strip().lower())
        if user is None or not verify_password(payload.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
            )
        token = self._create_session(session, user)
        session.commit()
        return user, token

    def current_user(self, session: Session, token: str | None) -> User:
        user = (
            self.repository.get_by_session(session, token_digest(token), datetime.now(UTC))
            if token
            else None
        )
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required"
            )
        return user

    def logout(self, session: Session, token: str | None) -> None:
        if token:
            self.repository.delete_session(session, token_digest(token))
            session.commit()

    def _create_session(self, session: Session, user: User) -> str:
        token = secrets.token_urlsafe(32)
        self.repository.add_session(
            session,
            AuthSession(
                token_hash=token_digest(token),
                user_id=user.id,
                expires_at=datetime.now(UTC) + SESSION_LIFETIME,
            ),
        )
        return token
