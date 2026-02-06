from fastapi import APIRouter
from app.api.v1 import roi, domains, health

api_router = APIRouter()
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(domains.router, prefix="/domains", tags=["Domains"])
api_router.include_router(roi.router, prefix="/roi", tags=["ROI"])