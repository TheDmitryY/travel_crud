from fastapi import APIRouter
from app.api.v1.auth_router import router as auth_router
from app.api.v1.projects_router import router as projects_router
from app.api.v1.places_router import router as places_router

router = APIRouter()
router.include_router(auth_router)
router.include_router(projects_router)
router.include_router(places_router)
