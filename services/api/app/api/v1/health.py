from fastapi import APIRouter

from app.core.database import check_database_connection

router = APIRouter(tags=["system"])


@router.get("/health")
def health_check() -> dict[str, str]:
    database_status = "connected" if check_database_connection() else "unavailable"
    return {"status": "ok", "service": "api", "database": database_status}
