from typing import Optional, List
from pydantic import BaseModel

class FinancialMetrics(BaseModel):
    annual_opex_baseline: float
    annual_opex_postai: float
    tco_baseline: float
    tco_postai: float
    annual_gross_savings: float
    monthly_gross_savings: float
    annual_net_savings: float
    total_net_benefit: float
    payback_months: float
    roi_percentage: float
    cost_reduction_percentage: float
    npv: Optional[float] = None
    npv_adjusted_roi: Optional[float] = None

class WorkforceMetrics(BaseModel):
    fte_reallocation: int
    fte_reduction_percentage: float
    annual_labor_cost_savings: float

class DomainD1Outputs(BaseModel):
    time_saved_per_transaction_hours: float
    efficiency_gain_percentage: float

class DomainOutputs(BaseModel):
    D1: Optional[DomainD1Outputs] = None

class SuggestedKPI(BaseModel):
    name: str
    formula: str
    rationale: str
    benchmark: Optional[str] = None

class ValidationResult(BaseModel):
    is_valid: bool
    errors: List[str] = []
    warnings: List[str] = []

class ROISimulationResult(BaseModel):
    executive_summary: str
    validation: ValidationResult
    financial_metrics: FinancialMetrics
    workforce_metrics: WorkforceMetrics
    domain_metrics: DomainOutputs
    suggested_kpis: List[SuggestedKPI]
    recommendations: List[str]