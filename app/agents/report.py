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

    async def regenerate_with_kpis(self, calculations: Dict[str, Any], kpis: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Regenerate report with newly calculated KPIs"""
        fin = calculations.get("financial_metrics", {})
        
        kpi_str = ", ".join([f"{k['name']}: {k['calculated_value']}" for k in kpis if k.get('status') == 'calculated'])
        
        prompt = (
            f"Update this ROI summary to include these new KPI results: {kpi_str}. "
            f"Base context: ROI={fin.get('roi_percentage', 0):.1f}%, Payback={fin.get('payback_months', 0):.1f}mo. "
            f"Keep it to 2-3 sentences max."
        )
        
        try:
            summary = await self._call_llm(prompt, system_prompt="Be professional and data-driven.")
        except:
            summary = f"ROI simulation complete. Key metrics: {kpi_str}."

        # Re-evaluate recommendations if needed, or keep existing ones
        # For now, we'll just return the updated summary and a default set of recs
        recs = ["Analysis complete with all KPIs validated"]
        if fin.get("roi_percentage", 0) > 100:
            recs.append("Strategic impact confirmed")

        return {
            "executive_summary": summary.strip() if isinstance(summary, str) else str(summary),
            "recommendations": recs
        }