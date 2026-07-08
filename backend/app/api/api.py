from fastapi import APIRouter
from app.api.endpoints import auth, projects, images, analysis, training, reports

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(images.router, prefix="/images", tags=["images"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["pipelines"])
api_router.include_router(training.router, prefix="/training", tags=["model-training"])
api_router.include_router(reports.router, prefix="/reports", tags=["reporting"])
