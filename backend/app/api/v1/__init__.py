from fastapi import APIRouter
from backend.app.api.v1.predict import router as predict_router
from backend.app.api.v1.health import router as health_router
from backend.app.api.v1.taxonomy import router as taxonomy_router

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(predict_router)
api_v1_router.include_router(health_router)
api_v1_router.include_router(taxonomy_router)
