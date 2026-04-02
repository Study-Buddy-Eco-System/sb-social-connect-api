from fastapi import FastAPI

from app.core.config import settings
from app.routers import connect_router

app = FastAPI(
    title=settings.APP_NAME,
    version='0.1.0',
    docs_url='/docs',
    redoc_url='/redoc',
)

app.include_router(connect_router, prefix='/api/v1')


@app.get('/health', tags=['health'])
def health_check() -> dict:
    return {'status': 'ok', 'service': 'social-connect'}
