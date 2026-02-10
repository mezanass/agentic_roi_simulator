import streamlit as st
import requests
import pandas as pd
import numpy as np
import base64
import plotly.express as px
from datetime import datetime

# --- 1. CONFIGURATION (Imported from your config.py) ---
try:
    from config import API_BASE_URL, DOMAINS, UNIVERSAL_INPUTS, DOMAIN_INPUTS
except ImportError:
    API_BASE_URL = "http://localhost:8000"
    DOMAINS = [{"id": "D1", "name": "Default grr", "description": "Description"}]
    UNIVERSAL_INPUTS = {"A.1 Project Parameters": []}
    DOMAIN_INPUTS = {}

# --- 2. PAGE SETUP & PREMIUM CSS ---
st.set_page_config(
    page_title="ROI Intelligence Tool",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def apply_custom_styles():
    style = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');

        .stApp {
            background-color: #041f24;
            background-image: radial-gradient(circle at 20% 30%, #063e44 0%, #041f24 100%);
            color: white !important;
            font-family: 'Inter', sans-serif;
        }

        .glass-card {
            background: rgba(255, 255, 255, 0.03);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 25px;
        }

        .stNumberInput input, .stTextArea textarea, .stTextInput input {
            background-color: rgba(255, 255, 255, 0.95) !important;
            color: #041f24 !important;
            border: 2px solid #00C9FF !important;
            border-radius: 10px !important;
        }

        ::placeholder { color: #666666 !important; opacity: 1; }

        .main-title {
            text-align: center;
            font-size: 3rem;
            background: linear-gradient(to right, #ffffff, #00C9FF);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
            padding: 20px 0;
            margin: 0;
        }

        .hero-title {
            font-size: 3.5rem;
            font-weight: 800;
            line-height: 1.1;
            margin-bottom: 20px;
            background: linear-gradient(to right, #ffffff, #00C9FF);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .feature-box {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 15px;
            padding: 20px;
            border: 1px solid rgba(0, 201, 255, 0.2);
            height: 100%;
        }

        .step-header {
            text-align: center;
            padding: 12px;
            border-radius: 10px;
            font-weight: 600;
            font-size: 0.85rem;
            letter-spacing: 1px;
            text-transform: uppercase;
        }

        .result-card {
            background: rgba(0, 0, 0, 0.4);
            border: 1px solid rgba(0, 201, 255, 0.3);
            border-radius: 15px;
            padding: 20px;
            text-align: center;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            height: 100%;
        }
        
        .result-value {
            color: #00C9FF;
            font-size: 28px;
            font-weight: 800;
            text-shadow: 0 0 10px rgba(0, 201, 255, 0.4);
        }

        .theme-header {
            background: linear-gradient(90deg, rgba(0, 201, 255, 0.15) 0%, transparent 100%);
            padding: 10px 15px;
            border-radius: 8px;
            border-left: 4px solid #00C9FF;
            margin: 25px 0 15px 0;
            color: #00C9FF !important;
            font-size: 13px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        label p { color: #a3b1b6 !important; font-weight: 500; }
        
        /* Updated Premium Button Style */
        div.stButton > button {
            border-radius: 12px !important;
            padding: 12px 30px !important;
            font-weight: 700 !important;
            text-transform: uppercase;
            letter-spacing: 1px;
            background: linear-gradient(90deg, #00C9FF 0%, #92FE9D 100%) !important;
            color: #041f24 !important;
            border: none !important;
            transition: all 0.3s ease;
        }

        div.stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0, 201, 255, 0.4);
        }
    </style>
    """
    st.markdown(style, unsafe_allow_html=True)

apply_custom_styles()

# --- 3. SESSION STATE & API LOGIC ---
def init_session_state():
    if "sim_step" not in st.session_state: st.session_state.sim_step = 0
    if "simulation_result" not in st.session_state: st.session_state.simulation_result = None
    if "form_data" not in st.session_state: 
        st.session_state.form_data = {"use_case": "", "selected_domains": ["D1"]}

init_session_state()

def call_simulate_api(payload: dict) -> dict:
    try:
        response = requests.post(f"{API_BASE_URL}/roi/simulate", json=payload, timeout=60)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"success": False, "error": str(e)}

# --- 4. DYNAMIC INPUT RENDERING ---
def render_input_field(input_def: dict, key_prefix: str = "", allow_empty: bool = True) -> any:
    field_id = input_def["id"]
    name = input_def["name"]
    unit = input_def.get("unit", "")
    required = input_def.get("required", False)
    field_type = input_def.get("type", "float")
    min_val = input_def.get("min")
    max_val = input_def.get("max")
    default = input_def.get("default")
    
    label = f"{field_id}: {name}" + (f" ({unit})" if unit else "") + (" *" if required else "")
    key = f"{key_prefix}_{field_id}"
    
    if not required and allow_empty:
        enabled = st.checkbox(f"Include {field_id}", value=default is not None, key=f"{key}_enabled")
        if not enabled:
            st.caption(f"_{label}: Not provided_")
            return None
    
    if field_type == "int":
        return st.number_input(label, min_value=int(min_val) if min_val is not None else None, 
                              max_value=int(max_val) if max_val is not None else None,
                              value=int(default) if default is not None else (int(min_val) if min_val is not None else 0),
                              step=1, key=key)
    else:
        return st.number_input(label, min_value=float(min_val) if min_val is not None else None,
                              max_value=float(max_val) if max_val is not None else None,
                              value=float(default) if default is not None else (float(min_val) if min_val is not None else 0.0),
                              key=key)

# --- 5. WIZARD STEPS ---

def step_0_landing():
    col1, col2 = st.columns([1.2, 1])
    with col1:
        st.markdown('<p style="color: #00C9FF; font-weight: 600; letter-spacing: 2px;">AI STRATEGY & ANALYTICS</p>', unsafe_allow_html=True)
        st.markdown('<h1 class="hero-title">Intelligence ROI Analysis</h1>', unsafe_allow_html=True)
        st.markdown("""
            <p style="font-size: 1.1rem; color: #a3b1b6; margin-bottom: 35px; line-height: 1.6;">
                Transform AI uncertainty into financial clarity. Our specialized ROI engine evaluates 
                your use cases to project savings, efficiency gains, and long-term strategic value 
                tailored to your business domains.
            </p>
        """, unsafe_allow_html=True)
        
        if st.button("Start Simulation 🎯", key="start_btn"):
            st.session_state.sim_step = 1
            st.rerun()

    with col2:
        st.markdown('<div style="padding: 20px; text-align: center;">', unsafe_allow_html=True)
        st.markdown("")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    features = [
        ("💰", "Financial Modeling", "Comprehensive NPV, ROI, and Payback calculations."),
        ("👥", "Human Capital", "Data-driven FTE reallocation and efficiency insights."),
        ("📈", "Growth Scaling", "Project 5-year impact based on implementation speed.")
    ]
    for i, (icon, title, desc) in enumerate(features):
        with [f1, f2, f3][i]:
            st.markdown(f"""
                <div class="feature-box">
                    <h3 style="color: #00C9FF;">{icon} {title}</h3>
                    <p style="color: #a3b1b6; font-size: 0.9rem;">{desc}</p>
                </div>
            """, unsafe_allow_html=True)

def render_wizard_bar():
    if st.session_state.sim_step == 0: return
    steps = ["Use Case", "Parameters", "Results", "Deep Dive"]
    cols = st.columns(len(steps))
    for i, step in enumerate(steps):
        is_active = st.session_state.sim_step == (i + 1)
        is_done = st.session_state.sim_step > (i + 1)
        color = "#00C9FF" if is_active else ("#92FE9D" if is_done else "#445a61")
        border = f"2px solid {color}" if is_active else "1px solid rgba(255,255,255,0.1)"
        cols[i].markdown(f'<div class="step-header" style="color:{color}; border-bottom:{border}; background:rgba(255,255,255,0.02)">STEP {i+1}: {step}</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

def step_1_general():
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    use_case = st.text_area("Use Case Description *", value=st.session_state.form_data["use_case"],
                           placeholder="Describe your AI implementation (minimum 20 characters)...", height=150)
    selected_domains = st.multiselect("Target Business Domains *", options=[d["id"] for d in DOMAINS],
                                     format_func=lambda x: f"{x}: {next((d['name'] for d in DOMAINS if d['id'] == x), x)}",
                                     default=st.session_state.form_data["selected_domains"])
    
    if st.button("Next: Configure Inputs →", use_container_width=True):
        if len(use_case) < 20 or not selected_domains:
            st.error("❌ Description must be at least 20 characters and a domain must be selected.")
        else:
            st.session_state.form_data.update({"use_case": use_case, "selected_domains": selected_domains})
            st.session_state.sim_step = 2
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

def step_2_inputs():
    st.markdown(f"### ⚙️ ROI Parameters")
    inputs_payload = {"universal_inputs": {}, "domain_inputs": {}}
    for group_name, fields in UNIVERSAL_INPUTS.items():
        st.markdown(f'<div class="theme-header">{group_name}</div>', unsafe_allow_html=True)
        cols = st.columns(2)
        for i, field in enumerate(fields):
            with cols[i % 2]:
                val = render_input_field(field, "universal")
                if val is not None: inputs_payload["universal_inputs"][field["id"]] = val

    for domain_id in st.session_state.form_data["selected_domains"]:
        domain_fields = DOMAIN_INPUTS.get(domain_id, [])
        if domain_fields:
            st.markdown(f'<div class="theme-header">🏷️ Domain: {domain_id}</div>', unsafe_allow_html=True)
            domain_values = {}
            cols = st.columns(2)
            for i, field in enumerate(domain_fields):
                with cols[i % 2]:
                    val = render_input_field(field, f"domain_{domain_id}")
                    if val is not None: domain_values[field["id"]] = val
            inputs_payload["domain_inputs"][domain_id] = domain_values

    st.markdown("<hr style='opacity:0.1'>", unsafe_allow_html=True)
    back, sim = st.columns([1, 4])
    if back.button("← Back"):
        st.session_state.sim_step = 1
        st.rerun()
    if sim.button("🚀 Run ROI Simulation", use_container_width=True):
        payload = {**st.session_state.form_data, **inputs_payload}
        with st.spinner("Analyzing data..."):
            result = call_simulate_api(payload)
            if result.get("success"):
                st.session_state.simulation_result = result
                st.session_state.sim_step = 3
                st.rerun()
            else:
                st.error(f"Error: {result.get('error')}")

def step_3_results():
    data = st.session_state.simulation_result.get("data", {})
    financial = data.get("financial_metrics", {})
    workforce = data.get("workforce_metrics", {})
    st.markdown(f"<div class='main-title'>Simulation Results</div>", unsafe_allow_html=True)
    st.markdown(f'<div class="glass-card" style="border-left: 5px solid #00C9FF;"><h4>📋 Summary</h4><p>{data.get("executive_summary", "")}</p></div>', unsafe_allow_html=True)
    
    st.markdown('<div class="theme-header">💰 Financial Performance</div>', unsafe_allow_html=True)
    f1, f2, f3, f4 = st.columns(4)
    metrics = [("ROI", f"{financial.get('roi_percentage', 0):.1f}%"), ("Payback", f"{financial.get('payback_months', 0):.1f} Mo"), 
               ("Annual Savings", f"{financial.get('annual_gross_savings', 0):,.0f} MAD"), ("Reduction", f"{financial.get('cost_reduction_percentage', 0):.1f}%")]
    for i, (l, v) in enumerate(metrics):
        with [f1, f2, f3, f4][i]: st.markdown(f'<div class="result-card"><div style="font-size:0.7rem; opacity:0.6;">{l}</div><div class="result-value">{v}</div></div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 4])
    if col1.button("← Adjust"): st.session_state.sim_step = 2; st.rerun()
    if col2.button("Detailed Analysis & Charts 📊", use_container_width=True): st.session_state.sim_step = 4; st.rerun()

def step_4_analysis():
    st.markdown("<h2 style='text-align:center;'>Deep Dive Analysis</h2>", unsafe_allow_html=True)
    if st.button("🔄 Start New Simulation", use_container_width=True):
        st.session_state.sim_step = 0
        st.session_state.simulation_result = None
        st.rerun()

# --- 6. MAIN ROUTER ---
def main():
    if st.session_state.sim_step > 0:
        st.markdown('<h1 class="main-title">ROI Intelligence Tool</h1>', unsafe_allow_html=True)
    
    render_wizard_bar()

    if st.session_state.sim_step == 0: step_0_landing()
    elif st.session_state.sim_step == 1: step_1_general()
    elif st.session_state.sim_step == 2: step_2_inputs()
    elif st.session_state.sim_step == 3: step_3_results()
    elif st.session_state.sim_step == 4: step_4_analysis()

    with st.sidebar:
        st.markdown("### 🏢 Profile")
        st.info(f"**Domains:** {', '.join(st.session_state.form_data['selected_domains'])}")
        if st.button("Reset All Data"):
            st.session_state.clear()
            st.rerun()

if __name__ == "__main__":
    main()