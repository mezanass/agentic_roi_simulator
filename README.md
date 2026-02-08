# 🎯 ROI Simulator MVP

An AI-powered ROI (Return on Investment) Simulator API built with FastAPI. It calculates and simulates ROI metrics for AI implementation projects, providing financial analysis, workforce impact assessment, and intelligent KPI recommendations.

## ✨ Features

- **Financial Metrics Calculation** - OPEX, TCO, ROI, payback period, NPV
- **Workforce Analysis** - FTE reallocation and labor cost savings
- **AI-Powered Insights** - LLM-generated KPIs and executive summaries
- **Dynamic KPI Calculation** - Auto-calculates KPIs when inputs available, prompts for missing data
- **Interactive Follow-up** - Session-based endpoint to provide missing inputs and complete KPI calculations
- **Multi-Domain Support** - 7 configurable business domains
- **Input Validation** - Comprehensive business rule validation

---

## 🏗️ Architecture

### Agent System

The application uses a **multi-agent orchestration pattern** with 6 specialized agents:

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                           🎭 OrchestratorAgent                               │
│                     (Master Coordinator - LLM-powered)                       │
│   Chains all agents together and manages the complete workflow               │
└────────────────────────────────────┬─────────────────────────────────────────┘
                                     │
        ┌────────────────────────────┼────────────────────────────┐
        │                            │                            │
        ▼                            ▼                            ▼
┌───────────────────┐    ┌───────────────────┐    ┌───────────────────────────┐
│ ValidationAgent   │    │ CalculationAgent  │    │   KPIDiscoveryAgent       │
│ (No LLM)          │    │ (No LLM)          │    │   (LLM-powered)           │
│                   │    │                   │    │                           │
│ • Business rules  │    │ • OPEX/TCO calc   │    │ • Suggests 3-5 KPIs       │
│ • Input validation│    │ • ROI/NPV calc    │    │ • Maps variables to data  │
│ • Error detection │    │ • Payback period  │    │ • Calculates or marks     │
│                   │    │ • Labor savings   │    │   as "pending"            │
└───────────────────┘    └───────────────────┘    └─────────────┬─────────────┘
                                                                │
                                                                ▼
                                                  ┌───────────────────────────┐
                                                  │  KPICalculationAgent      │
                                                  │  (No LLM)                 │
                                                  │                           │
                                                  │ • Safe formula evaluation │
                                                  │ • Variable resolution     │
                                                  │ • Arithmetic parsing      │
                                                  └─────────────┬─────────────┘
                                                                │
                                        ┌───────────────────────┴───────────┐
                                        │         Missing Inputs?           │
                                        └───────────┬───────────────────────┘
                               ┌────────────────────┴────────────────────┐
                               │ YES                                     │ NO
                               ▼                                         ▼
                    ┌────────────────────┐               ┌───────────────────────┐
                    │ 👤 HUMAN           │               │ ✅ KPI Calculated     │
                    │ INTERVENTION       │               │                       │
                    │                    │               │ Passes to ReportAgent │
                    │ Returns session_id │               └───────────┬───────────┘
                    │ User provides      │                           │
                    │ missing data via   │                           ▼
                    │ /calculate-kpi     │               ┌───────────────────────┐
                    └────────┬───────────┘               │    ReportAgent        │
                             │                           │    (LLM-powered)      │
                             │                           │                       │
                             └──────────────────────────▶│ • Executive summary   │
                                                         │ • Recommendations     │
                                                         └───────────────────────┘
```

| Agent | LLM Required | File | Purpose |
|-------|:------------:|------|---------|
| **BaseAgent** | - | `base.py` | Abstract base class with common LLM interface |
| **OrchestratorAgent** | ✅ | `orchestrator.py` | Master coordinator that chains all agents |
| **ValidationAgent** | ❌ | `validation.py` | Validates input parameters (business rules) |
| **CalculationAgent** | ❌ | `calculation.py` | Performs all financial/ROI calculations |
| **KPIDiscoveryAgent** | ✅ | `kpi_discovery.py` | Uses LLM to suggest KPIs with variable mappings |
| **KPICalculationAgent** | ❌ | `kpi_calculation.py` | Calculates KPIs from formulas and variables |
| **ReportAgent** | ✅ | `report.py` | Uses LLM to generate executive summaries |

### Project Structure

```
app/
├── main.py              # FastAPI app entry point
├── config.py            # Settings via pydantic-settings
├── core/
│   ├── llm_client.py    # Azure OpenAI async client wrapper
│   └── session_store.py # Session management for KPI follow-ups
├── models/
│   ├── inputs.py        # Input schemas (U1-U21, D1 params)
│   ├── outputs.py       # Output schemas (Financial, Workforce, KPIs)
│   └── requests.py      # Request/Response models
├── agents/
│   ├── base.py          # BaseAgent abstract class
│   ├── orchestrator.py  # Main workflow orchestrator
│   ├── validation.py    # Input validation logic
│   ├── calculation.py   # ROI/financial calculations
│   ├── kpi_discovery.py # LLM-powered KPI suggestions with variable mapping
│   ├── kpi_calculation.py # KPI formula evaluation
│   └── report.py        # LLM-powered report generation
└── api/
    ├── router.py        # Main API router
    └── v1/
        ├── health.py    # Health endpoint
        ├── domains.py   # Domains listing endpoint
        └── roi.py       # ROI simulation & validation endpoints
```

---

## 🌐 API Endpoints

All endpoints are prefixed with `/api/v1` (configurable via `API_V1_PREFIX`):

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/health` | Health check with LLM connection status |
| `GET` | `/api/v1/domains` | Lists all 7 supported business domains |
| `POST` | `/api/v1/roi/simulate` | **Main endpoint** - runs full ROI simulation with KPI calculation |
| `POST` | `/api/v1/roi/validate` | Validates inputs without running simulation |
| `POST` | `/api/v1/roi/calculate-kpi` | **Follow-up endpoint** - complete pending KPIs with missing inputs |

> [!IMPORTANT]
> **Endpoint Usage**: Use `/simulate` for new ROI simulations. Use `/calculate-kpi` for providing missing inputs after receiving a `session_id` from a pending KPI response. Do NOT send follow-up data to `/simulate`.

---

## 👤 Human-in-the-Loop Workflow

The system implements a **human-in-the-loop pattern** for dynamic KPI calculation. When the LLM suggests KPIs that require data not provided in the initial request, the system:

1. Returns partial results with `status: "pending"` for incomplete KPIs
2. Provides a `session_id` for follow-up
3. Lists `missing_inputs` telling you exactly what data is needed

### Workflow Diagram

```
┌─────────────────────┐     ┌─────────────────────┐     ┌─────────────────────┐
│   POST /simulate    │────▶│  Partial Results    │────▶│  User provides      │
│   (initial request) │     │  session_id: "abc"  │     │  missing data       │
│                     │     │  status: "pending"  │     │                     │
└─────────────────────┘     └─────────────────────┘     └──────────┬──────────┘
                                                                   │
                                                                   ▼
┌─────────────────────┐     ┌─────────────────────┐     ┌─────────────────────┐
│  Complete Results   │◀────│ POST /calculate-kpi │◀────│  Follow-up Request  │
│  status: "calculated"│     │  (NOT /simulate!)   │     │  with session_id    │
│  calculated_value   │     │                     │     │  + additional_inputs│
└─────────────────────┘     └─────────────────────┘     └─────────────────────┘
```

### Complete Example

**Step 1: Initial simulation (missing U21)**
```bash
curl -X POST 'http://localhost:8000/api/v1/roi/simulate' \
  -H 'Content-Type: application/json' \
  -d '{
    "use_case_description": "AI customer service automation",
    "selected_domains": ["D1", "D2"],
    "universal_inputs": {
      "U1": 52, "U3": 10, "U4": 15000, "U14": 200000,
      "U15": 6, "U16": 50000, "U18": 10000
    },
    "domain_inputs": {"D1": {"D1.1": 120, "D1.2": 45}}
  }'
```

**Response (KPI pending)**
```json
{
  "success": true,
  "data": {
    "suggested_kpis": [{
      "name": "Cost per Transaction",
      "status": "pending",
      "missing_inputs": ["U21: Annual Transaction Volume"]
    }],
    "session_id": "f589c1a1-ca01-46d0-8614-2f85ee9c991d"
  }
}
```

**Step 2: Provide missing input via `/calculate-kpi`**
```bash
curl -X POST 'http://localhost:8000/api/v1/roi/calculate-kpi' \
  -H 'Content-Type: application/json' \
  -d '{
    "session_id": "f589c1a1-ca01-46d0-8614-2f85ee9c991d",
    "additional_inputs": {"U21": 50000}
  }'
```

**Response (KPI calculated)**
```json
{
  "success": true,
  "calculated_kpis": [{
    "name": "Cost per Transaction",
    "status": "calculated",
    "calculated_value": 28.41
  }]
}
```

> [!NOTE]
> Sessions expire after **2 hours**. If your session has expired, run a new `/simulate` request.

### Supported Domains (D1-D7)

| ID | Name | Description |
|----|------|-------------|
| D1 | Operational Efficiency | Time savings, automation |
| D2 | Workforce Optimization | FTE reallocation |
| D3 | Quality & Accuracy | Error reduction |
| D4 | Customer Experience | CSAT, NPS |
| D5 | Risk Mitigation | Fraud detection |
| D6 | Revenue Growth | Churn reduction |
| D7 | Asset Optimization | Maintenance, uptime |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Azure OpenAI API access

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd agentic_roi_simulator
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # or
   .\venv\Scripts\activate   # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your Azure OpenAI credentials
   ```

5. **Run the server**
   ```bash
   uvicorn app.main:app --reload
   ```

6. **Access the API**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Docker Deployment

```bash
docker-compose up --build
```

---

## ⚙️ Configuration

Configure via environment variables or `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| `AZURE_OPENAI_API_KEY` | Your Azure OpenAI API key | *required* |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint URL | *required* |
| `AZURE_OPENAI_API_VERSION` | API version | `2024-02-15-preview` |
| `AZURE_OPENAI_DEPLOYMENT_NAME` | Model deployment name | `gpt-4o` |
| `APP_ENV` | Environment (development/production) | `development` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `API_V1_PREFIX` | API route prefix | `/api/v1` |

---

## 📝 Example Request

### ROI Simulation

```bash
curl -X POST "http://localhost:8000/api/v1/roi/simulate" \
  -H "Content-Type: application/json" \
  -d '{
    "use_case_description": "Implementing AI-powered customer service automation to reduce call handling time",
    "selected_domains": ["D1", "D2"],
    "universal_inputs": {
      "U1": 52,
      "U3": 10,
      "U4": 15000,
      "U14": 200000,
      "U15": 6,
      "U16": 50000,
      "U18": 10000
    },
    "domain_inputs": {
      "D1": {
        "D1.1": 120,
        "D1.2": 45
      }
    }
  }'
```

### Response

```json
{
  "success": true,
  "data": {
    "executive_summary": "ROI: 85.2% with 14.3 month payback.",
    "validation": {
      "is_valid": true,
      "errors": [],
      "warnings": []
    },
    "financial_metrics": {
      "annual_opex_baseline": 2070000.00,
      "annual_opex_postai": 1302000.00,
      "roi_percentage": 85.2,
      "payback_months": 14.3
    },
    "workforce_metrics": {
      "fte_reallocation": 4,
      "fte_reduction_percentage": 40.0,
      "annual_labor_cost_savings": 720000.00
    },
    "domain_metrics": {
      "D1": {
        "time_saved_per_transaction_hours": 1.25,
        "efficiency_gain_percentage": 62.5
      }
    },
    "suggested_kpis": [...],
    "recommendations": [...]
  }
}
```

---

## 🔄 Simulation Workflow

1. **Validation** → Check all 21 universal inputs (U1-U21) + domain inputs
2. **Calculation** → Compute OPEX, TCO, ROI, payback, NPV
3. **KPI Discovery** → LLM suggests 3-5 relevant KPIs
4. **Report Generation** → LLM creates executive summary + recommendations

---

## 🛠️ Tech Stack

- **Framework**: FastAPI 0.109.0
- **LLM**: Azure OpenAI (GPT-4o)
- **Validation**: Pydantic v2
- **Async HTTP**: httpx
- **Server**: Uvicorn

---

## 📚 Examples

### Example 1: Complete Simulation with Calculated KPI

**Request** (with U21 transaction volume provided):
```bash
curl -X POST 'http://localhost:8000/api/v1/roi/simulate' \
  -H 'Content-Type: application/json' \
  -d '{
    "use_case_description": "Implementing AI-powered customer service automation",
    "selected_domains": ["D1", "D2"],
    "universal_inputs": {
      "U1": 52, "U2": 10, "U3": 10, "U4": 15000, "U5": 0.15,
      "U6": 5000, "U7": 50000, "U8": 10000, "U9": 5000, "U10": 30000,
      "U11": 2000, "U12": 1000, "U13": 500, "U14": 200000, "U15": 6,
      "U16": 50000, "U17": 5000, "U18": 10000, "U19": 0.1, "U20": 10000,
      "U21": 1000
    },
    "domain_inputs": {"D1": {"D1.1": 120, "D1.2": 45}}
  }'
```

**Response** (KPI calculated):
```json
{
  "success": true,
  "data": {
    "executive_summary": "ROI: 299.0% with 3.0 month payback.",
    "financial_metrics": {
      "annual_opex_baseline": 2218500,
      "annual_opex_postai": 1420500,
      "roi_percentage": 299,
      "payback_months": 3
    },
    "suggested_kpis": [{
      "name": "Cost per Transaction",
      "formula": "OPEX / Transactions",
      "status": "calculated",
      "calculated_value": 1420.5,
      "variables": [
        {"variable_name": "OPEX", "source_key": "annual_opex_postai", "value": 1420500},
        {"variable_name": "Transactions", "source_key": "U21", "value": 1000}
      ],
      "missing_inputs": []
    }],
    "session_id": null
  }
}
```

---

### Example 2: Simulation with Missing KPI Input

**Request** (U21 omitted):
```bash
curl -X POST 'http://localhost:8000/api/v1/roi/simulate' \
  -H 'Content-Type: application/json' \
  -d '{
    "use_case_description": "Implementing AI-powered customer service automation",
    "selected_domains": ["D1", "D2"],
    "universal_inputs": {
      "U1": 52, "U2": 10, "U3": 10, "U4": 15000, "U5": 0.15,
      "U6": 5000, "U7": 50000, "U8": 10000, "U9": 5000, "U10": 30000,
      "U11": 2000, "U12": 1000, "U13": 500, "U14": 200000, "U15": 6,
      "U16": 50000, "U17": 5000, "U18": 10000, "U19": 0.1, "U20": 10000
    },
    "domain_inputs": {"D1": {"D1.1": 120, "D1.2": 45}}
  }'
```

**Response** (KPI pending with session_id):
```json
{
  "success": true,
  "data": {
    "suggested_kpis": [{
      "name": "Cost per Transaction",
      "status": "pending",
      "calculated_value": null,
      "variables": [
        {"variable_name": "OPEX", "value": 1420500},
        {"variable_name": "Transactions", "source_key": "U21", "value": null}
      ],
      "missing_inputs": ["U21: Annual Transaction Volume"]
    }],
    "session_id": "cb8e0cfa-6646-463b-8257-51c90706dc78"
  }
}
```

---

### Example 3: Follow-up KPI Calculation

**Request** (provide missing U21):
```bash
curl -X POST 'http://localhost:8000/api/v1/roi/calculate-kpi' \
  -H 'Content-Type: application/json' \
  -d '{
    "session_id": "cb8e0cfa-6646-463b-8257-51c90706dc78",
    "additional_inputs": {"U21": 50000}
  }'
```

**Response** (KPI now calculated):
```json
{
  "success": true,
  "calculated_kpis": [{
    "name": "Cost per Transaction",
    "status": "calculated",
    "calculated_value": 28.41,
    "variables": [
      {"variable_name": "OPEX", "value": 1420500},
      {"variable_name": "Transactions", "value": 50000}
    ],
    "missing_inputs": []
  }]
}
```

> **Note**: Sessions expire after 2 hours.

---

## 📄 License

MIT License
