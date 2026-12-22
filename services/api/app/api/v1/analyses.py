from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.ai.providers import MockProvider, OpenAIProvider
from app.core.auth import require_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models import User
from app.schemas.analysis import AnalysisRead
from app.services.analysis import AnalysisService
from app.storage.images import LocalImageStorage

router = APIRouter(tags=["analyses"])
DatabaseSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(require_user)]


def get_ai_provider():
    settings = get_settings()
    if settings.ai_provider.lower() == "openai":
        return OpenAIProvider(
            api_key=settings.openai_api_key,
            model_name=settings.ai_model,
            base_url=settings.openai_base_url,
            wire_api=settings.ai_wire_api,
            timeout_seconds=settings.ai_timeout_seconds,
        )
    return MockProvider(model_name=settings.ai_model)


def get_analysis_service() -> AnalysisService:
    settings = get_settings()
    return AnalysisService(
        provider=get_ai_provider(),
        storage=LocalImageStorage(settings.media_storage_dir),
        prompt_version=settings.ai_prompt_version,
    )


AnalysisServiceDependency = Annotated[AnalysisService, Depends(get_analysis_service)]


@router.post(
    "/observations/{observation_id}/analyze",
    response_model=AnalysisRead,
    status_code=status.HTTP_201_CREATED,
)
async def analyze_observation(
    observation_id: UUID,
    session: DatabaseSession,
    user: CurrentUser,
    service: AnalysisServiceDependency,
) -> AnalysisRead:
    analysis = await service.analyze(session, observation_id, user.id)
    return AnalysisRead.from_model(analysis)


@router.get("/analyses/{analysis_id}", response_model=AnalysisRead)
def get_analysis(
    analysis_id: UUID,
    session: DatabaseSession,
    user: CurrentUser,
    service: AnalysisServiceDependency,
) -> AnalysisRead:
    return AnalysisRead.from_model(service.get(session, analysis_id, user.id))


@router.get("/observations/{observation_id}/analyses", response_model=list[AnalysisRead])
def list_analyses(
    observation_id: UUID,
    session: DatabaseSession,
    user: CurrentUser,
    service: AnalysisServiceDependency,
) -> list[AnalysisRead]:
    return [
        AnalysisRead.from_model(item)
        for item in service.list(session, observation_id, user.id)
    ]
