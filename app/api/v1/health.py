from fastapi import APIRouter, Request
from app.models.requests import HealthResponse

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
async def health(request: Request):
    return HealthResponse(status="healthy", version="1.0.0", llm_connected=hasattr(request.app.state, "llm_client"))