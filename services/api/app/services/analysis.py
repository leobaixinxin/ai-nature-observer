import logging
from time import monotonic
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ai.prompts.observation_v1 import PROMPT_VERSION, build_prompt
from app.ai.providers.base import AIProvider, ImageInput, ProviderError
from app.ai.schemas.observation import ObservationAnalysis
from app.models import AIAnalysis
from app.repositories.analyses import AnalysisRepository
from app.repositories.media import MediaRepository
from app.repositories.observations import ObservationRepository
from app.storage.images import LocalImageStorage

logger = logging.getLogger(__name__)


class AnalysisService:
    def __init__(
        self,
        provider: AIProvider,
        storage: LocalImageStorage,
        repository: AnalysisRepository | None = None,
        observation_repository: ObservationRepository | None = None,
        media_repository: MediaRepository | None = None,
        prompt_version: str = PROMPT_VERSION,
    ) -> None:
        self.provider = provider
        self.storage = storage
        self.repository = repository or AnalysisRepository()
        self.observation_repository = observation_repository or ObservationRepository()
        self.media_repository = media_repository or MediaRepository()
        self.prompt_version = prompt_version

    async def analyze(self, session: Session, observation_id: UUID, owner_id: UUID) -> AIAnalysis:
        observation = self.observation_repository.get(session, observation_id, owner_id)
        if observation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Observation not found"
            )
        existing = self.repository.get_processing(session, observation_id, owner_id)
        if existing is not None:
            return existing
        media = self.media_repository.list_for_observation(session, observation_id)
        if not media:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Upload at least one image before analysis",
            )

        images: list[ImageInput] = []
        for asset in media:
            path = self.storage.path(asset.storage_key)
            if not path.is_file():
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="An observation image is unavailable",
                )
            images.append(ImageInput(mime_type=asset.mime_type, data=path.read_bytes()))

        analysis = AIAnalysis(
            observation_id=observation_id,
            provider=self.provider.name,
            model_name=self.provider.model_name,
            prompt_version=self.prompt_version,
            status="processing",
            result_json={},
        )
        self.repository.add(session, analysis)
        session.commit()
        session.refresh(analysis)

        started = monotonic()
        provider_response = None
        prompt = build_prompt(
            plant_name=observation.plant.name,
            species=observation.plant.species,
            note=observation.note,
        )
        try:
            provider_response = await self.provider.analyze(images, prompt)
            result = ObservationAnalysis.model_validate_json(provider_response.content)
        except ProviderError as exc:
            return self._fail(
                session,
                analysis,
                code=exc.code,
                raw_response=exc.raw_response,
                latency_ms=self._latency(started),
            )
        except (ValueError, TypeError):
            logger.warning("AI output validation failed", exc_info=True)
            return self._fail(
                session,
                analysis,
                code="invalid_output",
                raw_response=provider_response.raw_response if provider_response else None,
                latency_ms=self._latency(started),
            )
        except Exception:
            logger.exception("Unexpected AI provider failure")
            return self._fail(
                session,
                analysis,
                code="provider_exception",
                raw_response=provider_response.raw_response if provider_response else None,
                latency_ms=self._latency(started),
            )

        analysis.status = "succeeded"
        analysis.result_json = result.model_dump(mode="json")
        analysis.raw_response = provider_response.raw_response
        analysis.latency_ms = self._latency(started)
        analysis.input_tokens = provider_response.input_tokens
        analysis.output_tokens = provider_response.output_tokens
        session.commit()
        session.refresh(analysis)
        return analysis

    def get(self, session: Session, analysis_id: UUID, owner_id: UUID) -> AIAnalysis:
        analysis = self.repository.get(session, analysis_id, owner_id)
        if analysis is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")
        return analysis

    def list(self, session: Session, observation_id: UUID, owner_id: UUID) -> list[AIAnalysis]:
        if self.observation_repository.get(session, observation_id, owner_id) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Observation not found"
            )
        return self.repository.list_for_observation(session, observation_id, owner_id)

    @staticmethod
    def _latency(started: float) -> int:
        return max(0, round((monotonic() - started) * 1000))

    @staticmethod
    def _fail(
        session: Session,
        analysis: AIAnalysis,
        *,
        code: str,
        raw_response: dict | None,
        latency_ms: int,
    ) -> AIAnalysis:
        analysis.status = "failed"
        analysis.error_code = code
        analysis.raw_response = raw_response
        analysis.latency_ms = latency_ms
        session.commit()
        session.refresh(analysis)
        return analysis
