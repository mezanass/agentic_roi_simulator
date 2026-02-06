# 🎯 ROI Simulator MVP

An AI-powered ROI (Return on Investment) Simulator API built with FastAPI. It calculates and simulates ROI metrics for AI implementation projects, providing financial analysis, workforce impact assessment, and intelligent KPI recommendations.

## ✨ Features

- **Financial Metrics Calculation** - OPEX, TCO, ROI, payback period, NPV
- **Workforce Analysis** - FTE reallocation and labor cost savings
- **AI-Powered Insights** - LLM-generated KPIs and executive summaries
- **Multi-Domain Support** - 7 configurable business domains
- **Input Validation** - Comprehensive business rule validation

---

## 🏗️ Architecture

### Agent System

The application uses a **multi-agent orchestration pattern** with 5 specialized agents:

```
┌─────────────────────────────────────────────────────────────────┐
│                    OrchestratorAgent                            │
│            (Coordinates the entire workflow)                    │
└───────────────────────────┬─────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌───────────────┐ ┌─────────────────┐ ┌─────────────────────┐
│ Validation    │ │ Calculation     │ │ KPIDiscoveryAgent   │
│ Agent         │ │ Agent           │ │ (LLM-powered)       │
└───────────────┘ └─────────────────┘ └─────────────────────┘
                                              │
                                              ▼
                                      ┌─────────────────┐
                                      │ ReportAgent     │
                                      │ (LLM-powered)   │
                                      └─────────────────┘
```

| Agent | LLM Required | Purpose |
|-------|--------------|---------|
| **BaseAgent** | - | Abstract base class with common LLM interface |
| **OrchestratorAgent** | ✅ | Master coordinator that chains all agents |
| **ValidationAgent** | ❌ | Validates input parameters (business rules) |
| **CalculationAgent** | ❌ | Performs all financial/ROI calculations |
| **KPIDiscoveryAgent** | ✅ | Uses LLM to suggest relevant KPIs |
| **ReportAgent** | ✅ | Uses LLM to generate executive summaries |

### Project Structure

```
app/
├── main.py              # FastAPI app entry point
├── config.py            # Settings via pydantic-settings
├── core/
│   └── llm_client.py    # Azure OpenAI async client wrapper
├── models/
│   ├── inputs.py        # Input schemas (U1-U21, D1 params)
│   ├── outputs.py       # Output schemas (Financial, Workforce, KPIs)
│   └── requests.py      # Request/Response models
├── agents/
│   ├── base.py          # BaseAgent abstract class
│   ├── orchestrator.py  # Main workflow orchestrator
│   ├── validation.py    # Input validation logic
│   ├── calculation.py   # ROI/financial calculations
│   ├── kpi_discovery.py # LLM-powered KPI suggestions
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
| `POST` | `/api/v1/roi/simulate` | **Main endpoint** - runs full ROI simulation |
| `POST` | `/api/v1/roi/validate` | Validates inputs without running simulation |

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

## 📄 License

MIT License
