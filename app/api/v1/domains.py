from fastapi import APIRouter
from app.models.requests import DomainInfo, DomainListResponse

router = APIRouter()

DOMAINS = [
    DomainInfo(id="D1", name="Operational Efficiency", description="Time savings, automation"),
    DomainInfo(id="D2", name="Workforce Optimization", description="FTE reallocation"),
    DomainInfo(id="D3", name="Quality & Accuracy", description="Error reduction"),
    DomainInfo(id="D4", name="Customer Experience", description="CSAT, NPS"),
    DomainInfo(id="D5", name="Risk Mitigation", description="Fraud detection"),
    DomainInfo(id="D6", name="Revenue Growth", description="Churn reduction"),
    DomainInfo(id="D7", name="Asset Optimization", description="Maintenance, uptime"),
]

@router.get("", response_model=DomainListResponse)
async def list_domains():
    return DomainListResponse(success=True, data=DOMAINS)