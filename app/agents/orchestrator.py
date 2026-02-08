from typing import Any, Dict
from app.agents.base import BaseAgent
from app.agents.validation import ValidationAgent
from app.agents.calculation import CalculationAgent
from app.agents.kpi_discovery import KPIDiscoveryAgent
from app.agents.report import ReportAgent
from app.core.llm_client import AzureOpenAIClient
from app.core.session_store import SessionStore


class OrchestratorAgent(BaseAgent):
    def __init__(self, llm_client: AzureOpenAIClient):
        super().__init__(name="OrchestratorAgent", llm_client=llm_client)
        self.validation = ValidationAgent()
        self.calculation = CalculationAgent()
        self.kpi = KPIDiscoveryAgent(llm_client)
        self.report = ReportAgent(llm_client)

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        val = await self.validation.execute(payload)
        if not val["is_valid"]:
            return {"success": False, "error": "Validation failed", "validation": val}

        validated_inputs = val["validated_inputs"]
        calc = await self.calculation.execute({
            "validated_inputs": validated_inputs,
            "selected_domains": payload["selected_domains"]
        })
        
        if calc["financial_metrics"].get("roi_percentage", 100) < 15:
            val["warnings"].append("ROI below 15%")
        if calc["financial_metrics"].get("payback_months", 0) > 24:
            val["warnings"].append("Payback > 24 months")

        # Get KPIs with calculation status
        kpis = await self.kpi.execute({
            "calculations": calc,
            "validated_inputs": validated_inputs
        })
        
        suggested_kpis = kpis.get("suggested_kpis", [])
        
        rep = await self.report.execute({"calculations": calc, "validation": val})

        # Check if any KPIs are pending and save session
        session_id = None
        pending_kpis = [k for k in suggested_kpis if k.get("status") == "pending"]
        if pending_kpis:
            session_id = SessionStore.save_context(
                validated_inputs=validated_inputs,
                calculations=calc,
                pending_kpis=pending_kpis,
                initial_report={
                    "executive_summary": rep["executive_summary"],
                    "recommendations": rep["recommendations"],
                    "suggested_kpis": suggested_kpis,
                    "validation": val
                }
            )

        result = {
            "success": True,
            "data": {
                "executive_summary": rep["executive_summary"],
                "validation": {"is_valid": True, "errors": [], "warnings": val["warnings"]},
                "financial_metrics": calc["financial_metrics"],
                "workforce_metrics": calc["workforce_metrics"],
                "domain_metrics": calc["domain_metrics"],
                "suggested_kpis": suggested_kpis,
                "recommendations": rep["recommendations"],
            },
        }
        
        # Include session_id if there are pending KPIs
        if session_id:
            result["session_id"] = session_id
            
        return result