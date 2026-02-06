from typing import Any, Dict, List
from app.agents.base import BaseAgent
from app.core.llm_client import AzureOpenAIClient

class KPIDiscoveryAgent(BaseAgent):
    def __init__(self, llm_client: AzureOpenAIClient):
        super().__init__(name="KPIDiscoveryAgent", llm_client=llm_client)

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        fin = payload.get("calculations", {}).get("financial_metrics", {})
        prompt = f"""Suggest 3 KPIs for ROI={fin.get("roi_percentage", 0):.1f}%, Payback={fin.get("payback_months", 0):.1f}mo.
Return JSON: {{"suggested_kpis": [{{"name": "...", "formula": "...", "rationale": "...", "benchmark": "..."}}]}}"""
        try:
            r = await self._call_llm(prompt, system_prompt="Return only JSON.", response_format="json")
            return {"suggested_kpis": r.get("suggested_kpis", [])[:5] if isinstance(r, dict) else []}
        except:
            return {"suggested_kpis": [{"name": "Cost per Transaction", "formula": "OPEX / Transactions", "rationale": "Core metric", "benchmark": "Varies"}]}