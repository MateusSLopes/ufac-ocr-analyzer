from fastapi import APIRouter
from app.api.endpoints import courses, disciplines, documents, analysis

api_router = APIRouter()
api_router.include_router(courses.router, prefix="/courses", tags=["courses"])
api_router.include_router(disciplines.router, prefix="/disciplines", tags=["disciplines"])
api_router.include_router(documents.router, prefix="/documents", tags=["documents (OCR)"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
