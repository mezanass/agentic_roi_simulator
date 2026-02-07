from typing import Optional, List, Dict, Any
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
    """Legacy model for backward compatibility"""
    name: str
    formula: str
    rationale: str
    benchmark: Optional[str] = None

class KPIVariable(BaseModel):
    """Maps a formula variable to its data source"""
    variable_name: str          # e.g., "OPEX"
    source_type: str            # "input" | "calculated" | "unknown"
    source_key: Optional[str] = None   # e.g., "U21" or "annual_opex_postai"
    human_label: str            # e.g., "Number of Transactions"
    value: Optional[float] = None      # Actual value if available

class CalculatedKPI(BaseModel):
    """Enhanced KPI model with calculation support"""
    name: str
    formula: str
    rationale: str
    benchmark: Optional[str] = None
    # Calculation fields
    status: str = "pending"                  # "calculated" | "pending" | "error"
    calculated_value: Optional[float] = None
    variables: List[KPIVariable] = []        # Variable breakdown
    missing_inputs: List[str] = []           # Human-readable missing input names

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
    suggested_kpis: List[Any]  # List of SuggestedKPI or CalculatedKPI
    recommendations: List[str]
    session_id: Optional[str] = None  # Present if there are pending KPIs