# ================================================================
# ROI SIMULATOR MVP - COMPLETE CODE
# ================================================================
# Copy this entire file and run the setup script at the bottom
# to automatically create all files and folders
# ================================================================

REPO_STRUCTURE = {

# ======================== requirements.txt ========================
"requirements.txt": """fastapi==0.109.0
uvicorn[standard]==0.27.0
pydantic==2.5.3
pydantic-settings==2.1.0
python-dotenv==1.0.0
openai==1.12.0
httpx==0.26.0
pytest==7.4.4
pytest-asyncio==0.23.3
""",

# ======================== .env.example ========================
".env.example": """AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
APP_ENV=development
LOG_LEVEL=INFO
API_V1_PREFIX=/api/v1
""",

# ======================== .gitignore ========================
".gitignore": """__pycache__/
*.py[cod]
venv/
.env
.pytest_cache/
""",

# ======================== app/__init__.py ========================
"app/__init__.py": '"""ROI Simulator MVP."""',

# ======================== app/config.py ========================
"app/config.py": '''from functools import lru_cache
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    azure_openai_api_key: str
    azure_openai_endpoint: str
    azure_openai_api_version: str = "2024-02-15-preview"
    azure_openai_deployment_name: str = "gpt-4o"
    app_env: str = "development"
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"

    class Config:
        env_file = ".env"

@lru_cache
def get_settings() -> Settings:
    return Settings()
''',

# ======================== app/main.py ========================
"app/main.py": '''from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.api.router import api_router
from app.core.llm_client import AzureOpenAIClient

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    app.state.llm_client = AzureOpenAIClient(
        api_key=settings.azure_openai_api_key,
        endpoint=settings.azure_openai_endpoint,
        api_version=settings.azure_openai_api_version,
        deployment_name=settings.azure_openai_deployment_name,
    )
    yield

def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="ROI Simulator API", version="1.0.0", lifespan=lifespan)
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app

app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
''',

# ======================== app/core/__init__.py ========================
"app/core/__init__.py": '"""Core modules."""',

# ======================== app/core/llm_client.py ========================
"app/core/llm_client.py": '''import json
from typing import Any, Optional
from openai import AsyncAzureOpenAI

class AzureOpenAIClient:
    def __init__(self, api_key: str, endpoint: str, api_version: str, deployment_name: str):
        self.client = AsyncAzureOpenAI(api_key=api_key, api_version=api_version, azure_endpoint=endpoint)
        self.deployment_name = deployment_name

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, response_format: Optional[str] = None, temperature: float = 0.7, max_tokens: int = 2000) -> Any:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        kwargs = {"model": self.deployment_name, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
        if response_format == "json":
            kwargs["response_format"] = {"type": "json_object"}
        response = await self.client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content
        if response_format == "json":
            try:
                return json.loads(content)
            except:
                return {"raw": content}
        return content
''',

# ======================== app/models/__init__.py ========================
"app/models/__init__.py": '"""Pydantic models."""',

# ======================== app/models/inputs.py ========================
"app/models/inputs.py": '''from typing import Optional
from pydantic import BaseModel, Field

class UniversalInputs(BaseModel):
    U1: int = Field(..., ge=3)
    U2: Optional[float] = Field(None, ge=5, le=15)
    U3: int = Field(..., ge=1)
    U4: float = Field(..., ge=5000, le=100000)
    U5: float = Field(0.15, ge=0.05, le=0.25)
    U6: float = Field(5000, ge=0, le=20000)
    U7: float = Field(0, ge=0)
    U8: float = Field(0, ge=0)
    U9: float = Field(0, ge=0)
    U10: float = Field(0, ge=0)
    U11: float = Field(0, ge=0)
    U12: float = Field(0, ge=0)
    U13: float = Field(0, ge=0)
    U14: float = Field(..., ge=50000)
    U15: int = Field(..., ge=1)
    U16: float = Field(..., ge=10000)
    U17: float = Field(0, ge=0)
    U18: float = Field(..., ge=5000)
    U19: float = Field(0, ge=0, le=0.5)
    U20: float = Field(0, ge=0)
    U21: Optional[int] = Field(None, ge=100)

class DomainD1Inputs(BaseModel):
    D1_1: float = Field(..., ge=1, le=480, alias="D1.1")
    D1_2: float = Field(..., ge=0.5, alias="D1.2")
    class Config:
        populate_by_name = True

class DomainInputs(BaseModel):
    D1: Optional[DomainD1Inputs] = None
''',

# ======================== app/models/outputs.py ========================
"app/models/outputs.py": '''from typing import Optional, List
from pydantic import BaseModel

class FinancialMetrics(BaseModel):
    annual_opex_baseline: float
    annual_opex_postai: float
    tco_baseline: float
    tco_postai: float
    annual_gross_savings: float
    monthly_gross_savings: float
    annual_net_savings: float
    total_net_benefit: float
    payback_months: float
    roi_percentage: float
    cost_reduction_percentage: float
    npv: Optional[float] = None
    npv_adjusted_roi: Optional[float] = None

class WorkforceMetrics(BaseModel):
    fte_reallocation: int
    fte_reduction_percentage: float
    annual_labor_cost_savings: float

class DomainD1Outputs(BaseModel):
    time_saved_per_transaction_hours: float
    efficiency_gain_percentage: float

class DomainOutputs(BaseModel):
    D1: Optional[DomainD1Outputs] = None

class SuggestedKPI(BaseModel):
    name: str
    formula: str
    rationale: str
    benchmark: Optional[str] = None

class ValidationResult(BaseModel):
    is_valid: bool
    errors: List[str] = []
    warnings: List[str] = []

class ROISimulationResult(BaseModel):
    executive_summary: str
    validation: ValidationResult
    financial_metrics: FinancialMetrics
    workforce_metrics: WorkforceMetrics
    domain_metrics: DomainOutputs
    suggested_kpis: List[SuggestedKPI]
    recommendations: List[str]
''',

# ======================== app/models/requests.py ========================
"app/models/requests.py": '''from typing import List, Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field
from app.models.inputs import UniversalInputs, DomainInputs
from app.models.outputs import ROISimulationResult, ValidationResult

class DomainID(str, Enum):
    D1 = "D1"
    D2 = "D2"
    D3 = "D3"
    D4 = "D4"
    D5 = "D5"
    D6 = "D6"
    D7 = "D7"

class ROISimulationRequest(BaseModel):
    use_case_description: str = Field(..., min_length=20)
    selected_domains: List[DomainID] = Field(..., min_length=1)
    universal_inputs: UniversalInputs
    domain_inputs: Optional[DomainInputs] = None

class ROISimulationResponse(BaseModel):
    success: bool
    data: Optional[ROISimulationResult] = None
    error: Optional[str] = None

class ValidationRequest(BaseModel):
    universal_inputs: UniversalInputs
    domain_inputs: Optional[DomainInputs] = None
    selected_domains: List[DomainID] = []

class ValidationResponse(BaseModel):
    success: bool
    data: Optional[ValidationResult] = None

class DomainInfo(BaseModel):
    id: str
    name: str
    description: str

class DomainListResponse(BaseModel):
    success: bool
    data: List[DomainInfo]

class HealthResponse(BaseModel):
    status: str
    version: str
    llm_connected: bool
''',

# ======================== app/agents/__init__.py ========================
"app/agents/__init__.py": '"""Agent modules."""',

# ======================== app/agents/base.py ========================
"app/agents/base.py": '''from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import logging
from app.core.llm_client import AzureOpenAIClient

class BaseAgent(ABC):
    def __init__(self, name: str, llm_client: Optional[AzureOpenAIClient] = None):
        self.name = name
        self.llm = llm_client
        self.logger = logging.getLogger(f"agent.{name}")

    @abstractmethod
    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        pass

    async def _call_llm(self, prompt: str, system_prompt: Optional[str] = None, response_format: Optional[str] = None) -> Any:
        if not self.llm:
            raise RuntimeError(f"Agent {self.name} requires LLM")
        return await self.llm.generate(prompt=prompt, system_prompt=system_prompt, response_format=response_format)
''',

# ======================== app/agents/validation.py ========================
"app/agents/validation.py": '''from typing import Any, Dict, List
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
            dom = dom.model_dump(exclude_none=True)
        if dom:
            for v in dom.values():
                if v:
                    flat.update(v.model_dump(by_alias=True) if hasattr(v, "model_dump") else v)
        return flat
''',

# ======================== app/agents/calculation.py ========================
"app/agents/calculation.py": '''from typing import Any, Dict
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
''',

# ======================== app/agents/kpi_discovery.py ========================
"app/agents/kpi_discovery.py": '''from typing import Any, Dict, List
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
''',

# ======================== app/agents/report.py ========================
"app/agents/report.py": '''from typing import Any, Dict, List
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
''',

# ======================== app/agents/orchestrator.py ========================
"app/agents/orchestrator.py": '''from typing import Any, Dict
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
''',

# ======================== app/api/__init__.py ========================
"app/api/__init__.py": '"""API modules."""',

# ======================== app/api/router.py ========================
"app/api/router.py": '''from fastapi import APIRouter
from app.api.v1 import roi, domains, health

api_router = APIRouter()
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(domains.router, prefix="/domains", tags=["Domains"])
api_router.include_router(roi.router, prefix="/roi", tags=["ROI"])
''',

# ======================== app/api/v1/__init__.py ========================
"app/api/v1/__init__.py": '"""API v1."""',

# ======================== app/api/v1/health.py ========================
"app/api/v1/health.py": '''from fastapi import APIRouter, Request
from app.models.requests import HealthResponse

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
async def health(request: Request):
    return HealthResponse(status="healthy", version="1.0.0", llm_connected=hasattr(request.app.state, "llm_client"))
''',

# ======================== app/api/v1/domains.py ========================
"app/api/v1/domains.py": '''from fastapi import APIRouter
from app.models.requests import DomainInfo, DomainListResponse

router = APIRouter()

DOMAINS = [
    DomainInfo(id="D1", name="Operational Efficiency", description="Time savings, automation"),
    DomainInfo(id="D2", name="Workforce Optimization", description="FTE reallocation"),
    DomainInfo(id="D3", name="Quality & Accuracy", description="Error reduction"),
    DomainInfo(id="D4", name="Customer Experience", description="CSAT, NPS"),
    DomainInfo(id="D5", name="Risk Mitigation", description="Fraud detection"),
    DomainInfo(id="D6", name="Revenue Growth", description="Churn reduction"),
    DomainInfo(id="D7", name="Asset Optimization", description="Maintenance, uptime"),
]

@router.get("", response_model=DomainListResponse)
async def list_domains():
    return DomainListResponse(success=True, data=DOMAINS)
''',

# ======================== app/api/v1/roi.py ========================
"app/api/v1/roi.py": '''from fastapi import APIRouter, Request, HTTPException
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
''',

}

# ================================================================
# SETUP SCRIPT - Run this to create all files
# ================================================================
if __name__ == "__main__":
    import os
    
    print("Creating ROI Simulator MVP...")
    
    for filepath, content in REPO_STRUCTURE.items():
        # Create directories
        dirpath = os.path.dirname(filepath)
        if dirpath:
            os.makedirs(dirpath, exist_ok=True)
        
        # Write file
        with open(filepath, "w") as f:
            f.write(content.strip())
        print(f"  Created: {filepath}")
    
    print("\n✅ Done! Next steps:")
    print("  1. cp .env.example .env")
    print("  2. Edit .env with your Azure OpenAI credentials")
    print("  3. pip install -r requirements.txt")
    print("  4. uvicorn app.main:app --reload")
    print("  5. Open http://localhost:8000/docs")
