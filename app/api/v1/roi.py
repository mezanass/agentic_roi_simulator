from fastapi import APIRouter, Request, HTTPException
from app.models.requests import (
    ROISimulationRequest, ROISimulationResponse, 
    ValidationRequest, ValidationResponse,
    CalculateKPIRequest, CalculateKPIResponse
)
from app.models.outputs import (
    ROISimulationResult, ValidationResult, FinancialMetrics, 
    WorkforceMetrics, DomainOutputs, DomainD1Outputs, 
    SuggestedKPI, CalculatedKPI, KPIVariable
)
from app.agents.orchestrator import OrchestratorAgent
from app.agents.validation import ValidationAgent
from app.agents.kpi_calculation import KPICalculationAgent
from app.core.session_store import SessionStore

router = APIRouter()


@router.post("/simulate", response_model=ROISimulationResponse)
async def simulate(request: Request, body: ROISimulationRequest):
    """
    Run ROI simulation and return results with suggested KPIs.
    If any KPIs cannot be calculated due to missing inputs,
    a session_id will be returned for follow-up via /calculate-kpi.
    """
    try:
        result = await OrchestratorAgent(request.app.state.llm_client).execute({
            "use_case_description": body.use_case_description,
            "selected_domains": [d.value for d in body.selected_domains],
            "universal_inputs": body.universal_inputs,
            "domain_inputs": body.domain_inputs,
        })
        if not result.get("success"):
            return ROISimulationResponse(success=False, error=result.get("error"))
        
        d = result["data"]
        dm = d.get("domain_metrics", {})
        
        # Convert KPIs to response format
        kpis = []
        for k in d.get("suggested_kpis", []):
            if isinstance(k, dict):
                # New CalculatedKPI format
                variables = [KPIVariable(**v) for v in k.get("variables", [])]
                kpis.append(CalculatedKPI(
                    name=k["name"],
                    formula=k["formula"],
                    rationale=k["rationale"],
                    benchmark=k.get("benchmark"),
                    status=k.get("status", "pending"),
                    calculated_value=k.get("calculated_value"),
                    variables=variables,
                    missing_inputs=k.get("missing_inputs", [])
                ))
            else:
                # Legacy SuggestedKPI
                kpis.append(k)
        
        response_data = ROISimulationResult(
            executive_summary=d["executive_summary"],
            validation=ValidationResult(**d["validation"]),
            financial_metrics=FinancialMetrics(**d["financial_metrics"]),
            workforce_metrics=WorkforceMetrics(**d["workforce_metrics"]),
            domain_metrics=DomainOutputs(D1=DomainD1Outputs(**dm["D1"]) if "D1" in dm else None),
            suggested_kpis=kpis,
            recommendations=d.get("recommendations", []),
            session_id=result.get("session_id")  # Include session_id if present
        )
        
        return ROISimulationResponse(success=True, data=response_data)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/calculate-kpi", response_model=CalculateKPIResponse)
async def calculate_kpi(request: Request, body: CalculateKPIRequest):
    """
    Calculate pending KPIs with additional user-provided inputs.
    
    Requires a valid session_id from a previous /simulate call
    that had pending KPIs due to missing inputs.
    """
    # Retrieve session context
    context = SessionStore.get_context(body.session_id)
    if not context:
        raise HTTPException(
            status_code=404, 
            detail="Session not found or expired. Sessions expire after 2 hours."
        )
    
    # Calculate KPIs with additional inputs
    calc_agent = KPICalculationAgent()
    result = await calc_agent.execute({
        "pending_kpis": context["pending_kpis"],
        "context": {
            "validated_inputs": context["validated_inputs"],
            "calculations": context["calculations"]
        },
        "additional_inputs": body.additional_inputs
    })
    
    calculated_kpis = result.get("calculated_kpis", [])
    
    # Check if all KPIs were calculated
    still_pending = [k for k in calculated_kpis if k.get("status") == "pending"]
    
    # Prepare base response
    response_data = {
        "success": True,
        "calculated_kpis": calculated_kpis
    }
    
    if not still_pending:
        # All done, regenerate report
        from app.agents.report import ReportAgent
        rep_agent = ReportAgent(request.app.state.llm_client)
        
        rep = await rep_agent.regenerate_with_kpis(
            calculations=context["calculations"],
            kpis=calculated_kpis
        )
        
        # Populate full report fields
        calc = context["calculations"]
        dm = calc.get("domain_metrics", {})
        
        response_data.update({
            "executive_summary": rep["executive_summary"],
            "financial_metrics": FinancialMetrics(**calc["financial_metrics"]),
            "workforce_metrics": WorkforceMetrics(**calc["workforce_metrics"]),
            "domain_metrics": DomainOutputs(D1=DomainD1Outputs(**dm["D1"]) if "D1" in dm else None),
            "recommendations": rep["recommendations"]
        })
        
        # Clean up session
        SessionStore.delete_session(body.session_id)
    
    return CalculateKPIResponse(**response_data)


@router.post("/validate", response_model=ValidationResponse)
async def validate(body: ValidationRequest):
    r = await ValidationAgent().execute({
        "universal_inputs": body.universal_inputs, 
        "domain_inputs": body.domain_inputs, 
        "selected_domains": [d.value for d in body.selected_domains]
    })
    return ValidationResponse(
        success=True, 
        data=ValidationResult(is_valid=r["is_valid"], errors=r["errors"], warnings=r["warnings"])
    )