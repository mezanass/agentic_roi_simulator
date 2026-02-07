from typing import List, Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field
from app.models.inputs import UniversalInputs, DomainInputs
from app.models.outputs import ROISimulationResult, ValidationResult, FinancialMetrics, WorkforceMetrics, DomainOutputs

class DomainID(str, Enum):
    D1 = "D1"
    D2 = "D2"
    D3 = "D3"
    D4 = "D4"
    D5 = "D5"
    D6 = "D6"
    D7 = "D7"

class ROISimulationRequest(BaseModel):
    use_case_description: str = Field(..., min_length=20)
    selected_domains: List[DomainID] = Field(..., min_length=1)
    universal_inputs: UniversalInputs
    domain_inputs: Optional[DomainInputs] = None

class ROISimulationResponse(BaseModel):
    success: bool
    data: Optional[ROISimulationResult] = None
    error: Optional[str] = None

class ValidationRequest(BaseModel):
    universal_inputs: UniversalInputs
    domain_inputs: Optional[DomainInputs] = None
    selected_domains: List[DomainID] = []

class ValidationResponse(BaseModel):
    success: bool
    data: Optional[ValidationResult] = None

class DomainInfo(BaseModel):
    id: str
    name: str
    description: str

class DomainListResponse(BaseModel):
    success: bool
    data: List[DomainInfo]

class HealthResponse(BaseModel):
    status: str
    version: str
    llm_connected: bool

class CalculateKPIRequest(BaseModel):
    """Request to calculate pending KPIs with additional inputs"""
    session_id: str
    additional_inputs: Dict[str, float]  # e.g., {"U21": 50000}

class CalculateKPIResponse(BaseModel):
    """Response from /calculate-kpi endpoint"""
    success: bool
    calculated_kpis: Optional[List[Any]] = None  # List of CalculatedKPI
    error: Optional[str] = None
    # Full report fields (populated when all KPIs are calculated)
    executive_summary: Optional[str] = None
    financial_metrics: Optional[FinancialMetrics] = None
    workforce_metrics: Optional[WorkforceMetrics] = None
    domain_metrics: Optional[DomainOutputs] = None
    recommendations: Optional[List[str]] = None