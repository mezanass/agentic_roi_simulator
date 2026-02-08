"""
Configuration data for ROI Simulator frontend.
Contains domain definitions and input field specifications.
"""
import os

# API Configuration - uses environment variable for Docker, defaults to localhost for local dev
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1")

# Domain definitions (D1-D7)
DOMAINS = [
    {"id": "D1", "name": "Operational Efficiency & Process Automation", "description": "Reduces processing time, automates repetitive tasks"},
    {"id": "D2", "name": "Workforce Optimization & Labor Cost Management", "description": "FTE reallocation, labor cost reduction"},
    {"id": "D3", "name": "Quality & Accuracy Improvement", "description": "Error reduction, improved compliance"},
    {"id": "D4", "name": "Customer/Stakeholder Experience", "description": "Satisfaction scores, retention, NPS"},
    {"id": "D5", "name": "Risk Mitigation & Fraud Prevention", "description": "Fraud detection, claim leakage reduction"},
    {"id": "D6", "name": "Revenue Growth & Optimization", "description": "Revenue retention, churn reduction"},
    {"id": "D7", "name": "Asset & Infrastructure Optimization", "description": "Predictive maintenance, uptime improvements"},
]

# Universal inputs (U1-U21) grouped by category
UNIVERSAL_INPUTS = {
    "A.1 Project Parameters": [
        {"id": "U1", "name": "Project Duration", "unit": "Weeks", "type": "int", "required": True, "min": 3, "default": 52},
        {"id": "U2", "name": "Discount Rate (WACC)", "unit": "%", "type": "float", "required": False, "min": 5.0, "max": 15.0, "default": 10},
    ],
    "A.2 Baseline Labor Costs (Pre-AI)": [
        {"id": "U3", "name": "Baseline FTEs", "unit": "Count", "type": "int", "required": True, "min": 1, "default": 10},
        {"id": "U4", "name": "Avg Fully Loaded Cost per FTE", "unit": "MAD/month", "type": "float", "required": True, "min": 5000, "max": 100000, "default": 15000},
        {"id": "U5", "name": "HR/Management Overhead", "unit": "%", "type": "float", "required": True, "min": 0.05, "max": 0.25, "default": 0.15},
        {"id": "U6", "name": "Training Cost per FTE", "unit": "MAD/year", "type": "float", "required": False, "min": 0, "max": 20000, "default": 5000},
    ],
    "A.3 Baseline Infrastructure Costs (Pre-AI)": [
        {"id": "U7", "name": "Rent/Facility Costs", "unit": "MAD/year", "type": "float", "required": False, "min": 0, "default": 50000},
        {"id": "U8", "name": "Utilities", "unit": "MAD/year", "type": "float", "required": False, "min": 0, "default": 10000},
        {"id": "U9", "name": "IT Equipment & Maintenance", "unit": "MAD/year", "type": "float", "required": False, "min": 0, "default": 5000},
        {"id": "U10", "name": "Software Licenses", "unit": "MAD/year", "type": "float", "required": False, "min": 0, "default": 30000},
        {"id": "U11", "name": "Insurance", "unit": "MAD/year", "type": "float", "required": False, "min": 0, "default": 2000},
        {"id": "U12", "name": "Taxes & Compliance", "unit": "MAD/year", "type": "float", "required": False, "min": 0, "default": 1000},
        {"id": "U13", "name": "Other Operational Costs", "unit": "MAD/year", "type": "float", "required": False, "min": 0, "default": 500},
    ],
    "A.4 AI Implementation CAPEX": [
        {"id": "U14", "name": "AI Implementation CAPEX", "unit": "MAD", "type": "float", "required": True, "min": 50000, "default": 200000},
    ],
    "A.5 Post-AI Workforce": [
        {"id": "U15", "name": "Post-AI FTEs Required", "unit": "Count", "type": "int", "required": True, "min": 1, "default": 6},
    ],
    "A.6 Post-AI Platform Costs": [
        {"id": "U16", "name": "AI Platform Subscription", "unit": "MAD/year", "type": "float", "required": True, "min": 10000, "default": 50000},
        {"id": "U17", "name": "API Usage Costs", "unit": "MAD/year", "type": "float", "required": False, "min": 0, "default": 5000},
        {"id": "U18", "name": "AI Maintenance & Support", "unit": "MAD/year", "type": "float", "required": True, "min": 5000, "default": 10000},
    ],
    "A.7 Post-AI Infrastructure Adjustments": [
        {"id": "U19", "name": "Space Reduction", "unit": "%", "type": "float", "required": False, "min": 0, "max": 0.5, "default": 0.1},
        {"id": "U20", "name": "Retired Software Licenses", "unit": "MAD/year", "type": "float", "required": False, "min": 0, "default": 10000},
    ],
    "A.8 Volume Metrics": [
        {"id": "U21", "name": "Monthly Transaction Volume", "unit": "Count", "type": "int", "required": False, "min": 100},
    ],
}

# Domain-specific inputs (shown when domain is selected)
DOMAIN_INPUTS = {
    "D1": [
        {"id": "D1.1", "name": "Baseline AHT (Avg Handling Time)", "unit": "Minutes", "type": "float", "required": True, "min": 1, "max": 480, "default": 120},
        {"id": "D1.2", "name": "Post-AI AHT", "unit": "Minutes", "type": "float", "required": True, "min": 0.5, "default": 45},
    ],
    "D2": [],  # Uses only universal inputs
    "D3": [
        {"id": "D3.1", "name": "Baseline Error Rate", "unit": "%", "type": "float", "required": False, "min": 0, "max": 100},
        {"id": "D3.2", "name": "Post-AI Error Rate", "unit": "%", "type": "float", "required": False, "min": 0, "max": 100},
        {"id": "D3.3", "name": "Baseline Accuracy Rate", "unit": "%", "type": "float", "required": False, "min": 0, "max": 100},
        {"id": "D3.4", "name": "Post-AI Accuracy Rate", "unit": "%", "type": "float", "required": False, "min": 0, "max": 100},
        {"id": "D3.5", "name": "Annual Rework/Quality Costs (Baseline)", "unit": "MAD/year", "type": "float", "required": False, "min": 0},
        {"id": "D3.6", "name": "Expected Post-AI Quality Costs", "unit": "MAD/year", "type": "float", "required": False, "min": 0},
    ],
    "D4": [
        {"id": "D4.1", "name": "Baseline CSAT (Customer Satisfaction)", "unit": "% or Score", "type": "float", "required": False, "min": 0, "max": 100},
        {"id": "D4.2", "name": "Post-AI CSAT", "unit": "% or Score", "type": "float", "required": False, "min": 0, "max": 100},
        {"id": "D4.3", "name": "Baseline NPS (Net Promoter Score)", "unit": "Score", "type": "float", "required": False, "min": -100, "max": 100},
        {"id": "D4.4", "name": "Post-AI NPS", "unit": "Score", "type": "float", "required": False, "min": -100, "max": 100},
        {"id": "D4.5", "name": "Baseline Response Time", "unit": "Hours", "type": "float", "required": False, "min": 0.1},
        {"id": "D4.6", "name": "Post-AI Response Time", "unit": "Hours", "type": "float", "required": False, "min": 0.05},
    ],
    "D5": [
        {"id": "D5.1", "name": "Annual Fraud Losses (Baseline)", "unit": "MAD/year", "type": "float", "required": False, "min": 0},
        {"id": "D5.2", "name": "Expected Fraud Detection Improvement", "unit": "%", "type": "float", "required": False, "min": 0, "max": 100},
        {"id": "D5.3", "name": "Annual Claim Leakage (Baseline)", "unit": "MAD/year", "type": "float", "required": False, "min": 0},
        {"id": "D5.4", "name": "Expected Leakage Reduction", "unit": "%", "type": "float", "required": False, "min": 0, "max": 100},
    ],
    "D6": [
        {"id": "D6.1", "name": "Annual Revenue (Target Area)", "unit": "MAD/year", "type": "float", "required": False, "min": 100000},
        {"id": "D6.2", "name": "Baseline Churn Rate", "unit": "%", "type": "float", "required": False, "min": 0, "max": 100},
        {"id": "D6.3", "name": "Post-AI Churn Rate", "unit": "%", "type": "float", "required": False, "min": 0, "max": 100},
        {"id": "D6.4", "name": "Customer Lifetime Value (CLV)", "unit": "MAD", "type": "float", "required": False, "min": 100},
        {"id": "D6.5", "name": "Current Customer Base", "unit": "Count", "type": "int", "required": False, "min": 10},
    ],
    "D7": [
        {"id": "D7.1", "name": "Annual Maintenance Costs (Baseline)", "unit": "MAD/year", "type": "float", "required": False, "min": 0},
        {"id": "D7.2", "name": "Expected Maintenance Reduction", "unit": "%", "type": "float", "required": False, "min": 0, "max": 50},
        {"id": "D7.3", "name": "Baseline Uptime", "unit": "%", "type": "float", "required": False, "min": 0, "max": 100},
        {"id": "D7.4", "name": "Post-AI Uptime", "unit": "%", "type": "float", "required": False, "min": 0, "max": 99.99},
        {"id": "D7.5", "name": "Downtime Cost per Hour", "unit": "MAD/hour", "type": "float", "required": False, "min": 0},
    ],
}
