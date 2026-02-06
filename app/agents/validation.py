from typing import Any, Dict, List
from app.agents.base import BaseAgent

class ValidationAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="ValidationAgent", llm_client=None)

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        errors, warnings = [], []
        inputs = self._flatten(payload)
        
        if inputs.get("U15", 0) >= inputs.get("U3", 1):
            errors.append("Post-AI FTEs must be less than Baseline FTEs")
        if inputs.get("U20", 0) > inputs.get("U10", 0):
            errors.append("Retired software cannot exceed baseline")
        if inputs.get("D1.2", 0) >= inputs.get("D1.1", 1) and "D1" in payload.get("selected_domains", []):
            errors.append("Post-AI AHT must be less than Baseline AHT")
        
        if inputs.get("U3", 1) > 0 and (inputs["U3"] - inputs.get("U15", 0)) / inputs["U3"] > 0.5:
            warnings.append("High FTE reduction (>50%)")
        if inputs.get("U14", 0) > 10_000_000:
            warnings.append("Large CAPEX (>10M MAD)")
        
        return {"is_valid": len(errors) == 0, "errors": errors, "warnings": warnings, "validated_inputs": inputs if not errors else None}

    def _flatten(self, payload: Dict) -> Dict:
        flat = {}
        uni = payload.get("universal_inputs", {})
        flat.update(uni.model_dump() if hasattr(uni, "model_dump") else uni)
        dom = payload.get("domain_inputs", {})
        if dom and hasattr(dom, "model_dump"):
            dom = dom.model_dump(exclude_none=True, by_alias=True)
        if dom:
            for v in dom.values():
                if v:
                    flat.update(v.model_dump(by_alias=True) if hasattr(v, "model_dump") else v)
        return flat