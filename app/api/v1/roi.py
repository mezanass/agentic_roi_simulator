from fastapi import APIRouter, Request, HTTPException
from app.models.requests import ROISimulationRequest, ROISimulationResponse, ValidationRequest, ValidationResponse
from app.models.outputs import ROISimulationResult, ValidationResult, FinancialMetrics, WorkforceMetrics, DomainOutputs, DomainD1Outputs, SuggestedKPI
from app.agents.orchestrator import OrchestratorAgent
from app.agents.validation import ValidationAgent

router = APIRouter()

@router.post("/simulate", response_model=ROISimulationResponse)
async def simulate(request: Request, body: ROISimulationRequest):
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
        return ROISimulationResponse(success=True, data=ROISimulationResult(
            executive_summary=d["executive_summary"],
            validation=ValidationResult(**d["validation"]),
            financial_metrics=FinancialMetrics(**d["financial_metrics"]),
            workforce_metrics=WorkforceMetrics(**d["workforce_metrics"]),
            domain_metrics=DomainOutputs(D1=DomainD1Outputs(**dm["D1"]) if "D1" in dm else None),
            suggested_kpis=[SuggestedKPI(**k) for k in d.get("suggested_kpis", [])],
            recommendations=d.get("recommendations", []),
        ))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/validate", response_model=ValidationResponse)
async def validate(body: ValidationRequest):
    r = await ValidationAgent().execute({"universal_inputs": body.universal_inputs, "domain_inputs": body.domain_inputs, "selected_domains": [d.value for d in body.selected_domains]})
    return ValidationResponse(success=True, data=ValidationResult(is_valid=r["is_valid"], errors=r["errors"], warnings=r["warnings"]))