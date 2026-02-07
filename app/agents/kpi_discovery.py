"""KPI Discovery Agent - Suggests and attempts to calculate KPIs"""
from typing import Any, Dict, List
from app.agents.base import BaseAgent
from app.agents.kpi_calculation import KPICalculationAgent
from app.core.llm_client import AzureOpenAIClient
from app.models.outputs import CalculatedKPI, KPIVariable


# Map of common input codes to human-readable labels
INPUT_LABELS = {
    "U1": "Analysis Period (weeks)",
    "U2": "Discount Rate (%)",
    "U3": "Baseline FTE Count",
    "U4": "Average Monthly Salary (MAD)",
    "U5": "Benefits Loading Factor",
    "U6": "Annual Training Cost per FTE (MAD)",
    "U7": "Office/Facility Rent (MAD/year)",
    "U8": "Utilities (MAD/year)",
    "U9": "Maintenance Costs (MAD/year)",
    "U10": "Current Software Licenses (MAD/year)",
    "U11": "Hardware Depreciation (MAD/year)",
    "U12": "Network/Telecom (MAD/year)",
    "U13": "Other IT Costs (MAD/year)",
    "U14": "Total AI Implementation CAPEX (MAD)",
    "U15": "Post-AI FTE Count",
    "U16": "AI Platform Subscription (MAD/year)",
    "U17": "AI Maintenance & Support (MAD/year)",
    "U18": "Cloud/Infrastructure for AI (MAD/year)",
    "U19": "Facility Reduction Factor",
    "U20": "Retired Software Value (MAD/year)",
    "U21": "Annual Transaction Volume",
    "D1.1": "Baseline Average Handling Time (minutes)",
    "D1.2": "Post-AI Average Handling Time (minutes)",
}


class KPIDiscoveryAgent(BaseAgent):
    """
    Discovers and calculates KPIs using LLM for suggestions and variable mapping.
    """
    
    def __init__(self, llm_client: AzureOpenAIClient):
        super().__init__(name="KPIDiscoveryAgent", llm_client=llm_client)
        self.calc_agent = KPICalculationAgent()

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Suggest KPIs and attempt to calculate them.
        
        Args:
            payload: {
                "calculations": dict with financial_metrics, workforce_metrics, domain_metrics
                "validated_inputs": dict of user inputs
            }
            
        Returns:
            {
                "suggested_kpis": List of CalculatedKPI with status
            }
        """
        calculations = payload.get("calculations", {})
        validated_inputs = payload.get("validated_inputs", {})
        fin = calculations.get("financial_metrics", {})
        
        # Build context summary for LLM
        context_summary = self._build_context_summary(calculations, validated_inputs)
        
        # Step 1: Get KPI suggestions with variable mappings from LLM
        prompt = f"""Based on this ROI analysis, suggest 3 relevant KPIs.
ROI: {fin.get("roi_percentage", 0):.1f}%
Payback: {fin.get("payback_months", 0):.1f} months
Annual Savings: {fin.get("annual_gross_savings", 0):,.0f} MAD

Available data:
{context_summary}

For EACH KPI, specify the exact variables needed and map them to available data.

Return JSON only:
{{
  "suggested_kpis": [
    {{
      "name": "KPI Name",
      "formula": "Variable1 / Variable2",
      "rationale": "Why this KPI matters",
      "benchmark": "Industry benchmark or 'Varies'",
      "variables": [
        {{
          "variable_name": "Variable1",
          "source_type": "calculated",
          "source_key": "annual_opex_postai",
          "human_label": "Annual OPEX Post-AI"
        }},
        {{
          "variable_name": "Variable2", 
          "source_type": "input",
          "source_key": "U21",
          "human_label": "Annual Transaction Volume"
        }}
      ]
    }}
  ]
}}

Rules:
- source_type must be "input" (user-provided) or "calculated" (from financial/workforce metrics)
- source_key must be a real key like "U21", "annual_opex_postai", "annual_labor_cost_savings"
- Only suggest KPIs that can be calculated from available or requestable data
"""

        try:
            llm_response = await self._call_llm(
                prompt, 
                system_prompt="You are a financial analyst. Return only valid JSON.",
                response_format="json"
            )
            
            raw_kpis = llm_response.get("suggested_kpis", []) if isinstance(llm_response, dict) else []
            
        except Exception:
            # Fallback to default KPI
            raw_kpis = [self._get_default_kpi()]
        
        # Step 2: Process each KPI and attempt calculation
        context = {
            "validated_inputs": validated_inputs,
            "calculations": calculations
        }
        
        processed_kpis = []
        for raw_kpi in raw_kpis[:5]:  # Limit to 5 KPIs
            processed = self._process_kpi(raw_kpi, context)
            processed_kpis.append(processed)
        
        return {"suggested_kpis": processed_kpis}
    
    def _build_context_summary(self, calculations: Dict, validated_inputs: Dict) -> str:
        """Build a summary of available data for the LLM prompt."""
        lines = []
        
        # Financial metrics
        fin = calculations.get("financial_metrics", {})
        if fin:
            lines.append("Financial Metrics (source_type: calculated):")
            for key, val in fin.items():
                if val is not None:
                    lines.append(f"  - {key}: {val}")
        
        # Workforce metrics
        wf = calculations.get("workforce_metrics", {})
        if wf:
            lines.append("Workforce Metrics (source_type: calculated):")
            for key, val in wf.items():
                lines.append(f"  - {key}: {val}")
        
        # User inputs
        lines.append("Available Inputs (source_type: input):")
        for key, val in validated_inputs.items():
            label = INPUT_LABELS.get(key, key)
            lines.append(f"  - {key} ({label}): {val}")
        
        # Note missing common inputs
        if "U21" not in validated_inputs:
            lines.append("Missing Inputs (can be requested from user):")
            lines.append(f"  - U21 ({INPUT_LABELS['U21']}): NOT PROVIDED")
        
        return "\n".join(lines)
    
    def _process_kpi(self, raw_kpi: Dict, context: Dict) -> Dict:
        """Process a raw KPI from LLM and attempt calculation."""
        # Normalize variable structure
        variables = []
        for var in raw_kpi.get("variables", []):
            source_key = var.get("source_key", "")
            variables.append({
                "variable_name": var.get("variable_name", ""),
                "source_type": var.get("source_type", "unknown"),
                "source_key": source_key,
                "human_label": var.get("human_label", INPUT_LABELS.get(source_key, source_key)),
                "value": None
            })
        
        kpi_data = {
            "name": raw_kpi.get("name", "Unknown KPI"),
            "formula": raw_kpi.get("formula", ""),
            "rationale": raw_kpi.get("rationale", ""),
            "benchmark": raw_kpi.get("benchmark", "Varies"),
            "variables": variables,
            "status": "pending",
            "calculated_value": None,
            "missing_inputs": []
        }
        
        # Try to calculate using KPICalculationAgent
        calc_result = self.calc_agent._calculate_single_kpi(
            kpi_data,
            self.calc_agent._build_value_context(
                context.get("validated_inputs", {}),
                context.get("calculations", {}),
                {}
            )
        )
        
        return calc_result
    
    def _get_default_kpi(self) -> Dict:
        """Return a default KPI when LLM fails."""
        return {
            "name": "Cost per Transaction",
            "formula": "OPEX / Transactions",
            "rationale": "Core efficiency metric showing operational cost per unit of work",
            "benchmark": "Varies by industry",
            "variables": [
                {
                    "variable_name": "OPEX",
                    "source_type": "calculated",
                    "source_key": "annual_opex_postai",
                    "human_label": "Annual OPEX Post-AI"
                },
                {
                    "variable_name": "Transactions",
                    "source_type": "input",
                    "source_key": "U21",
                    "human_label": "Annual Transaction Volume"
                }
            ]
        }