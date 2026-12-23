from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.analyses import router as analyses_router
from app.api.v1.auth import router as auth_router
from app.api.v1.health import router as health_router
from app.api.v1.media import router as media_router
from app.api.v1.observations import router as observations_router
from app.api.v1.plants import router as plants_router
from app.api.v1.reviews import router as reviews_router
from app.core.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(title="AI Nature Observer API", version="0.1.0")
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(health_router, prefix=settings.api_prefix)
    application.include_router(auth_router, prefix=settings.api_prefix)
    application.include_router(media_router, prefix=settings.api_prefix)
    application.include_router(plants_router, prefix=settings.api_prefix)
    application.include_router(observations_router, prefix=settings.api_prefix)
    application.include_router(analyses_router, prefix=settings.api_prefix)
    application.include_router(reviews_router, prefix=settings.api_prefix)
    return application


app = create_app()
