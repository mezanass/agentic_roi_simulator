from typing import Any, Dict
from app.agents.base import BaseAgent

class CalculationAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="CalculationAgent", llm_client=None)

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        i = payload["validated_inputs"]
        domains = payload.get("selected_domains", [])

        labor_base = (i["U3"] * i["U4"] * 12) * (1 + i.get("U5", 0.15)) + i.get("U6", 5000) * i["U3"]
        labor_post = (i["U15"] * i["U4"] * 12) * (1 + i.get("U5", 0.15)) + i.get("U6", 5000) * i["U15"]
        
        infra_base = sum(i.get(f"U{x}", 0) for x in range(7, 14))
        rent_post = i.get("U7", 0) * (1 - i.get("U19", 0))
        soft_post = i.get("U10", 0) - i.get("U20", 0)
        ai_costs = i["U16"] + i.get("U17", 0) + i["U18"]
        infra_post = rent_post + i.get("U8", 0) + i.get("U9", 0) + soft_post + ai_costs + sum(i.get(f"U{x}", 0) for x in range(11, 14))

        opex_base = labor_base + infra_base
        opex_post = labor_post + infra_post
        years = i["U1"] / 52

        gross = opex_base - opex_post
        monthly = gross / 12
        net = gross - (i["U14"] / years) if years > 0 else 0
        benefit = (gross * years) - i["U14"]
        payback = i["U14"] / monthly if monthly > 0 else 999
        roi = (benefit / i["U14"]) * 100 if i["U14"] > 0 else 0
        cost_red = ((opex_base - opex_post) / opex_base) * 100 if opex_base > 0 else 0

        result = {
            "financial_metrics": {
                "annual_opex_baseline": round(opex_base, 2), "annual_opex_postai": round(opex_post, 2),
                "tco_baseline": round(opex_base * years, 2), "tco_postai": round(i["U14"] + opex_post * years, 2),
                "annual_gross_savings": round(gross, 2), "monthly_gross_savings": round(monthly, 2),
                "annual_net_savings": round(net, 2), "total_net_benefit": round(benefit, 2),
                "payback_months": round(payback, 1), "roi_percentage": round(roi, 1), "cost_reduction_percentage": round(cost_red, 1),
            },
            "workforce_metrics": {
                "fte_reallocation": i["U3"] - i["U15"],
                "fte_reduction_percentage": round((i["U3"] - i["U15"]) / i["U3"] * 100, 1) if i["U3"] > 0 else 0,
                "annual_labor_cost_savings": round((i["U3"] - i["U15"]) * i["U4"] * 12, 2),
            },
            "domain_metrics": {},
        }

        if i.get("U2"):
            npv = sum(net / ((1 + i["U2"]/100) ** t) for t in range(1, int(years) + 1))
            result["financial_metrics"]["npv"] = round(npv, 2)
            result["financial_metrics"]["npv_adjusted_roi"] = round((npv - i["U14"]) / i["U14"] * 100, 1) if i["U14"] > 0 else 0

        if "D1" in domains and i.get("D1.1") and i.get("D1.2"):
            result["domain_metrics"]["D1"] = {
                "time_saved_per_transaction_hours": round((i["D1.1"] - i["D1.2"]) / 60, 3),
                "efficiency_gain_percentage": round((i["D1.1"] - i["D1.2"]) / i["D1.1"] * 100, 1),
            }
        return result