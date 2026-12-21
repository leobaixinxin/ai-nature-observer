from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.models import AuthSession, Plant, User


class UserRepository:
    def get_by_username(self, session: Session, username: str) -> User | None:
        return session.scalar(select(User).where(User.username == username))

    def get_by_session(self, session: Session, token_hash: str, now: datetime) -> User | None:
        return session.scalar(
            select(User)
            .join(AuthSession)
            .where(AuthSession.token_hash == token_hash, AuthSession.expires_at > now)
        )

    def has_users(self, session: Session) -> bool:
        return session.scalar(select(User.id).limit(1)) is not None

    def add(self, session: Session, user: User) -> None:
        session.add(user)
        session.flush()

    def add_session(self, session: Session, auth_session: AuthSession) -> None:
        session.add(auth_session)

    def delete_session(self, session: Session, token_hash: str) -> None:
        session.execute(delete(AuthSession).where(AuthSession.token_hash == token_hash))

    def claim_legacy_plants(self, session: Session, user_id: UUID) -> None:
        session.execute(update(Plant).where(Plant.owner_id.is_(None)).values(owner_id=user_id))
