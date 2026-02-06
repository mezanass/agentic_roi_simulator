from typing import Any, Dict, List
from app.agents.base import BaseAgent
from app.core.llm_client import AzureOpenAIClient

class ReportAgent(BaseAgent):
    def __init__(self, llm_client: AzureOpenAIClient):
        super().__init__(name="ReportAgent", llm_client=llm_client)

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        fin = payload.get("calculations", {}).get("financial_metrics", {})
        wf = payload.get("calculations", {}).get("workforce_metrics", {})
        
        prompt = f"Write 2-sentence summary: ROI={fin.get('roi_percentage', 0):.1f}%, Payback={fin.get('payback_months', 0):.1f}mo, Savings={fin.get('annual_gross_savings', 0):,.0f} MAD"
        try:
            summary = await self._call_llm(prompt, system_prompt="Be concise.")
        except:
            summary = f"ROI: {fin.get('roi_percentage', 0):.1f}% with {fin.get('payback_months', 0):.1f} month payback."

        recs = []
        if fin.get("roi_percentage", 0) > 100:
            recs.append("Strong ROI - consider accelerated timeline")
        if fin.get("payback_months", 0) > 24:
            recs.append("Long payback - consider phased approach")
        if not recs:
            recs.append("Proceed with planning")

        return {"executive_summary": summary.strip() if isinstance(summary, str) else str(summary), "recommendations": recs}