from typing import Any, Dict
from app.agents.base import BaseAgent
from app.agents.validation import ValidationAgent
from app.agents.calculation import CalculationAgent
from app.agents.kpi_discovery import KPIDiscoveryAgent
from app.agents.report import ReportAgent
from app.core.llm_client import AzureOpenAIClient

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

        calc = await self.calculation.execute({"validated_inputs": val["validated_inputs"], "selected_domains": payload["selected_domains"]})
        
        if calc["financial_metrics"].get("roi_percentage", 100) < 15:
            val["warnings"].append("ROI below 15%")
        if calc["financial_metrics"].get("payback_months", 0) > 24:
            val["warnings"].append("Payback > 24 months")

        kpis = await self.kpi.execute({"calculations": calc})
        rep = await self.report.execute({"calculations": calc, "validation": val})

        return {
            "success": True,
            "data": {
                "executive_summary": rep["executive_summary"],
                "validation": {"is_valid": True, "errors": [], "warnings": val["warnings"]},
                "financial_metrics": calc["financial_metrics"],
                "workforce_metrics": calc["workforce_metrics"],
                "domain_metrics": calc["domain_metrics"],
                "suggested_kpis": kpis.get("suggested_kpis", []),
                "recommendations": rep["recommendations"],
            },
        }