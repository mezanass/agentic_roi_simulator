from pydoc import classname
import streamlit as st
import requests
import pandas as pd
import numpy as np
import base64
import plotly.express as px
from datetime import datetime
import os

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
    # Load and encode background image
    background_image_path = os.path.join(os.path.dirname(__file__), "images", "background.png")
    background_image_b64 = ""
    
    if os.path.exists(background_image_path):
        with open(background_image_path, "rb") as img_file:
            background_image_b64 = base64.b64encode(img_file.read()).decode()
    
    style = f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
        .bg-overlay-container {{
            position: fixed;
            top: 0; left: 0; width: 100vw; height: 100vh;
            background-color: rgba(0, 0, 0, 0.1); 
            background-image: url('data:image/png;base64,{background_image_b64}'),
                              radial-gradient(circle at 20% 30%, rgba(6, 62, 68, 0.7) 0%, rgba(4, 31, 36, 0.8) 100%);
            background-size: cover; background-position: center;
            background-blend-mode: darken;
            filter: brightness(0.8) blur(6px); 
            z-index: -100; transform: scale(1.05);
        }}

        .stApp {{
            background: transparent; color: white !important;
        }}

        .glass-card {{
            background: rgba(255, 255, 255, 0.03);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 25px;
        }}

        .stNumberInput input, .stTextArea textarea, .stTextInput input {{
            background-color: rgba(255, 255, 255, 0.95) !important;
            color: #041f24 !important;
            border: 2px solid #00C9FF !important;
            border-radius: 10px !important;
        }}

        ::placeholder {{ color: #666666 !important; opacity: 1; }}

        .main-title {{
            text-align: center;
            font-size: 3rem;
            background: linear-gradient(to right, #ffffff, #00C9FF);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
            padding: 20px 0;
            margin: 0;
        }}

        .hero-title {{
            font-size: 3.5rem;
            font-weight: 800;
            line-height: 1.1;
            margin-bottom: 20px;
            background: linear-gradient(to right, #ffffff, #00C9FF);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        .feature-box {{
            background: rgba(255, 255, 255, 0.05);
            border-radius: 15px;
            padding: 20px;
            border: 1px solid rgba(0, 201, 255, 0.2);
            height: 100%;
        }}

        .step-header {{
            text-align: center;
            padding: 12px;
            border-radius: 10px;
            font-weight: 600;
            font-size: 0.85rem;
            letter-spacing: 1px;
            text-transform: uppercase;
        }}

        .result-card {{
            background: rgba(0, 0, 0, 0.4);
            border: 1px solid rgba(0, 201, 255, 0.3);
            border-radius: 15px;
            padding: 20px;
            text-align: center;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            height: 100%;
        }}
        
        .result-value {{
            color: #00C9FF;
            font-size: 28px;
            font-weight: 800;
            text-shadow: 0 0 10px rgba(0, 201, 255, 0.4);
        }}

        .theme-header {{
            background: linear-gradient(90deg, rgba(0, 201, 255, 0.15) 0%, transparent 100%);
            padding: 10px 15px;
            border-radius: 8px;
            border-left: 4px solid #00C9FF;
            margin: 25px 0 15px 0;
            color: #00C9FF !important;
            font-size: 20px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        label p {{ color: #a3b1b6 !important; font-weight: 500; }}
        
        /* Updated Premium Button Style */
        div.stButton > button {{
            border-radius: 12px !important;
            padding: 12px 30px !important;
            font-weight: 700 !important;
            text-transform: uppercase;
            letter-spacing: 1px;
            background: linear-gradient(90deg, #00C9FF 0%, #92FE9D 100%) !important;
            color: #041f24 !important;
            border: none !important;
            transition: all 0.3s ease;
        }}

        div.stButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0, 201, 255, 0.4);
        }}
        
        .pending-kpi {{
            background: rgba(255, 193, 7, 0.1);
            border-left: 3px solid #FFC107;
            padding: 15px;
            border-radius: 8px;
            margin: 10px 0;
        }}
        
        /* Expander styling with dark semi-transparent background - single layer only */
        [data-testid="stExpander"] {{
            background: rgba(0, 0, 0, 0.3) !important;
            backdrop-filter: blur(15px) !important;
            border: 1px solid rgba(0, 201, 255, 0.2) !important;
            border-radius: 10px !important;
            margin: 10px 0 !important;
        }}
        
        /* Make all nested divs transparent to avoid multiple transparency layers */
        [data-testid="stExpander"] > div {{
            background: transparent !important;
        }}
        
        [data-testid="stExpander"] > div > div {{
            background: transparent !important;
        }}
        
        [data-testid="stExpander"] > div > div > div {{
            background: transparent !important;
        }}
        
        /* Legacy class selectors - also make transparent */
        .stExpander {{
            background: transparent !important;
        }}
        
        .stExpander > div {{
            background: transparent !important;
        }}
        
        .stExpander > div > div {{
            background: transparent !important;
        }}
        
        /* Fix for expander content when expanded - make transparent */
        .streamlit-expanderHeader {{
            background: transparent !important;
        }}
        
        .streamlit-expanderContent {{
            background: transparent !important;
            color: white !important;
        }}
        
        /* Target the actual content container inside expander */
        .stExpanderContent {{
            background: transparent !important;
        }}
        
        /* Make all child elements transparent except inputs */
        [data-testid="stExpander"] * {{
            background-color: transparent !important;
        }}
        
        /* Exception: keep input fields with their white background */
        .stExpander .stNumberInput input,
        .stExpander .stTextArea textarea,
        .stExpander .stTextInput input,
        .stExpander .stSelectbox select {{
            background-color: rgba(255, 255, 255, 0.95) !important;
        }}
    </style>
    """
    st.markdown(style, unsafe_allow_html=True)
    st.markdown('<div class="bg-overlay-container"></div>', unsafe_allow_html=True)

apply_custom_styles()

# --- 3. SESSION STATE & API LOGIC ---
def init_session_state():
    if "sim_step" not in st.session_state: st.session_state.sim_step = 0
    if "simulation_result" not in st.session_state: st.session_state.simulation_result = None
    if "session_id" not in st.session_state: st.session_state.session_id = None
    if "pending_kpis" not in st.session_state: st.session_state.pending_kpis = []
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

def call_calculate_kpi_api(session_id: str, additional_inputs: dict) -> dict:
    try:
        response = requests.post(
            f"{API_BASE_URL}/roi/calculate-kpi",
            json={"session_id": session_id, "additional_inputs": additional_inputs},
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"success": False, "error": str(e)}

# --- 4. DYNAMIC INPUT RENDERING ---
def render_input_field(input_def: dict, key_prefix: str = "", allow_empty: bool = True) -> any:
    """Render a single input field based on its definition.
    
    For optional fields, shows a checkbox to enable/disable the field.
    When disabled, the field returns None (empty).
    """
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
    
    # For optional fields, add a checkbox to enable/disable
    if not required and allow_empty:
        enabled = st.checkbox(f"Include {field_id}", value=default is not None, key=f"{key}_enabled")
        if not enabled:
            st.caption(f"_{label}: Not provided_")
            return None
    
    if field_type == "int":
        return st.number_input(
            label,
            min_value=int(min_val) if min_val is not None else None,
            max_value=int(max_val) if max_val is not None else None,
            value=int(default) if default is not None else (int(min_val) if min_val is not None else 0),
            step=1, key=key
        )
    else:
        return st.number_input(
            label,
            min_value=float(min_val) if min_val is not None else None,
            max_value=float(max_val) if max_val is not None else None,
            value=float(default) if default is not None else (float(min_val) if min_val is not None else 0.0),
            key=key
        )


# --- 4.5. KPI RENDERING ---
def render_kpis(kpis: list, session_id: str = None):
    """Display KPIs with pending/calculated status."""
    st.subheader("Suggested KPIs")
    
    pending_kpis = []
    
    for kpi in kpis:
        status = kpi.get("status", "pending")
        name = kpi.get("name", "Unknown KPI")
        formula = kpi.get("formula", "")
        
        if status == "calculated":
            value = kpi.get("calculated_value")
            st.success(f"✅ **{name}**: {value:,.2f}" if value else f"✅ **{name}**")
            with st.expander(f"Details for {name}"):
                st.write(f"**Formula**: {formula}")
                st.write(f"**Rationale**: {kpi.get('rationale', '')}")
                if kpi.get("benchmark"):
                    st.write(f"**Benchmark**: {kpi.get('benchmark')}")
        else:
            pending_kpis.append(kpi)
            missing = kpi.get("missing_inputs", [])
            st.warning(f"⏳ **{name}** - Pending")
            st.markdown(f"""
            <div class="pending-kpi">
                <strong>Formula:</strong> {formula}<br>
                <strong>Missing Inputs:</strong> {', '.join(missing)}
            </div>
            """, unsafe_allow_html=True)
    
    # Store pending KPIs and session_id for follow-up
    if pending_kpis and session_id:
        st.session_state.pending_kpis = pending_kpis
        st.session_state.session_id = session_id


def render_pending_kpi_form():
    """Render form to collect missing inputs for pending KPIs."""
    if not st.session_state.pending_kpis or not st.session_state.session_id:
        return
    
    st.markdown("---")
    st.subheader("Complete Pending KPIs")
    st.info("Some KPIs require additional inputs. Please provide the missing values below.")
    
    # Collect all unique missing inputs
    missing_inputs = set()
    for kpi in st.session_state.pending_kpis:
        for missing in kpi.get("missing_inputs", []):
            missing_inputs.add(missing)
    
    if not missing_inputs:
        return
    
    additional_values = {}
    
    with st.form("missing_inputs_form"):
        st.write("**Missing Inputs:**")
        
        for missing_label in missing_inputs:
            # Parse the input ID from the label (e.g., "U21: Monthly Transaction Volume" -> "U21")
            input_id = missing_label.split(":")[0].strip() if ":" in missing_label else missing_label
            
            # Find the input definition if available
            input_def = None
            for group_fields in UNIVERSAL_INPUTS.values():
                for field in group_fields:
                    if field["id"] == input_id:
                        input_def = field
                        break
            
            # Also check domain inputs
            if not input_def:
                for domain_fields in DOMAIN_INPUTS.values():
                    for field in domain_fields:
                        if field["id"] == input_id:
                            input_def = field
                            break
            
            if input_def:
                value = render_input_field(input_def, "missing")
            else:
                value = st.number_input(missing_label, key=f"missing_{input_id}")
            
            additional_values[input_id] = value
        
        submitted = st.form_submit_button("Recalculate KPIs", type="primary")
        
        if submitted:
            with st.spinner("Calculating KPIs..."):
                result = call_calculate_kpi_api(
                    st.session_state.session_id,
                    additional_values
                )
                
                if result.get("success"):
                    st.success("✅ KPIs calculated successfully!")
                    
                    # Display calculated KPIs
                    calculated_kpis = result.get("calculated_kpis", [])
                    if calculated_kpis:
                        st.markdown("#### ✅ Newly Calculated KPIs")
                        for kpi in calculated_kpis:
                            if kpi.get("status") == "calculated":
                                value = kpi.get('calculated_value')
                                if value is not None:
                                    st.write(f"**{kpi['name']}**: {value:,.2f}")
                                else:
                                    st.write(f"**{kpi['name']}**: Calculated")
                    
                    # Show updated executive summary if available
                    if result.get("executive_summary"):
                        st.markdown("### Updated Executive Summary")
                        st.write(result["executive_summary"])
                    
                    # Update the simulation result with new KPI data
                    if calculated_kpis and st.session_state.simulation_result:
                        # Merge new KPI data into existing result
                        existing_kpis = st.session_state.simulation_result.get("data", {}).get("suggested_kpis", [])
                        kpi_dict = {kpi.get("name"): kpi for kpi in existing_kpis}
                        for new_kpi in calculated_kpis:
                            kpi_dict[new_kpi.get("name")] = new_kpi
                        st.session_state.simulation_result["data"]["suggested_kpis"] = list(kpi_dict.values())
                        
                        # Update recommendations if provided
                        if result.get("recommendations"):
                            st.session_state.simulation_result["data"]["recommendations"] = result["recommendations"]
                    
                    # Clear pending state
                    st.session_state.pending_kpis = []
                    st.session_state.session_id = None
                    st.rerun()
                else:
                    st.error(f"❌ Error: {result.get('error', 'Unknown error')}")


# --- 5. WIZARD STEPS ---

def step_0_landing():
    """
    Renders a centered, high-impact landing page with a scaled hero image 
    and a strategic call-to-action button.
    """
    # 1. Centered Header Text
    st.markdown("""
        <div style="text-align: center; padding: 10px 0 5px 0;">
            <p style="color: #00C9FF; font-weight: 600; letter-spacing: 3px; text-transform: uppercase; margin-bottom: 5px;">
                AI Strategy & Analytics
            </p>
            <h1 style="font-size: 2.8rem; font-weight: 800; margin-bottom: 15px; line-height: 1.1;">
                Intelligence <span style="color: #00C9FF;">ROI</span> Analysis
            </h1>
            <div style="max-width: 650px; margin: 0 auto;">
                <p style="font-size: 1.05rem; color: #a3b1b6; line-height: 1.5; margin-bottom: 20px;">
                    Transform AI uncertainty into financial clarity. Our specialized ROI engine evaluates 
                    your use cases to project savings, efficiency gains, and long-term strategic value.
                </p>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 2. Controlled Image Scaling and Action Button
    col_main_1, col_main_2, col_main_3 = st.columns([1, 1.8, 1])
    
    with col_main_2:
        # Image Logic with size constraints
        landing_image_path = os.path.join(os.path.dirname(__file__), "images", "landing.png")
        if os.path.exists(landing_image_path):
            with open(landing_image_path, "rb") as img_file:
                landing_image_b64 = base64.b64encode(img_file.read()).decode()
            
            st.markdown(f"""
                <div style="text-align: center; margin-bottom: 25px;">
                    <div style="display: inline-block; background: rgba(255, 255, 255, 0.03); 
                                border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 15px; 
                                padding: 10px; box-shadow: 0 10px 30px rgba(0,0,0,0.3);
                                max-width: 450px;">
                        <img src="data:image/png;base64,{landing_image_b64}" 
                             style="width: 100%; max-height: 400px; object-fit: contain; border-radius: 10px; display: block;">
                    </div>
                </div>
            """, unsafe_allow_html=True)
        else:
            st.warning("Landing image asset not found.")

        # CTA Button Centered Under Image
        sub_col1, sub_col2, sub_col3 = st.columns([1, 2, 1])
        with sub_col2:
            if st.button("Start Simulation", key="start_btn", use_container_width=True):
                st.session_state.sim_step = 1
                st.rerun()

    # 3. Bottom Features Grid (Compact)
    st.markdown("<br>", unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    features = [
        ("💰", "Financial Modeling", "Comprehensive ROI and Payback calculations."),
        ("👥", "Human Capital", "Data-driven FTE reallocation insights."),
        ("📈", "Growth Scaling", "Project impact and implementation velocity.")
    ]
    
    for i, (icon, title, desc) in enumerate(features):
        with [f1, f2, f3][i]:
            st.markdown(f"""
                <div style="background: rgba(15, 23, 42, 0.4); padding: 15px; border-radius: 12px; 
                            border-bottom: 2px solid #00C9FF; text-align: center; min-height: 120px;">
                    <div style="font-size: 1.5rem; margin-bottom: 5px;">{icon}</div>
                    <h5 style="color: #fff; margin-bottom: 5px;">{title}</h5>
                    <p style="color: #a3b1b6; font-size: 0.85rem; line-height: 1.3;">{desc}</p>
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
        cols[i].markdown(f"""
            <div class="step-header" style="color:{color}; border-bottom:{border}; background:rgba(255,255,255,0.02)">
                STEP {i+1}: {step}
            </div>
        """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

def step_1_general():
    use_case = st.text_area(
        "Use Case Description *",
        value=st.session_state.form_data["use_case"],
        placeholder="Describe your AI implementation (minimum 20 characters)...",
        height=150
    )
    
    selected_domains = st.multiselect(
        "Target Business Domains *",
        options=[d["id"] for d in DOMAINS],
        format_func=lambda x: next((d['name'] for d in DOMAINS if d['id'] == x), x),
        default=st.session_state.form_data["selected_domains"]
    )
    
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Next: Configure Inputs →", use_container_width=True, type="primary"):
        if len(use_case) < 20:
            st.error("❌ Description must be at least 20 characters.")
        elif not selected_domains:
            st.error("❌ Please select at least one domain.")
        else:
            st.session_state.form_data["use_case"] = use_case
            st.session_state.form_data["selected_domains"] = selected_domains
            st.session_state.sim_step = 2
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

def step_2_inputs():
    st.markdown(f"### ⚙️ ROI Parameters")
    
    # Universal Inputs
    st.subheader("Universal Inputs")
    inputs_payload = {"universal_inputs": {}}
    for group_name, fields in UNIVERSAL_INPUTS.items():
        with st.expander(f"{group_name}", expanded=group_name == "A.1 Project Parameters"):
            cols = st.columns(2)
            for i, field in enumerate(fields):
                with cols[i % 2]:
                    val = render_input_field(field, "universal")
                    # Only include non-None values
                    if val is not None: inputs_payload["universal_inputs"][field["id"]] = val

    # Domain Inputs
    st.subheader("Domain-Specific Inputs")
    inputs_payload["domain_inputs"] = {}
    for domain_id in st.session_state.form_data["selected_domains"]:
        domain_fields = DOMAIN_INPUTS.get(domain_id, [])
        if domain_fields:
            domain_name = next((d["name"] for d in DOMAINS if d["id"] == domain_id), domain_id)
            with st.expander(f"{domain_id}: {domain_name}", expanded=True):

                domain_values = {}
                cols = st.columns(2)
                for i, field in enumerate(domain_fields):
                    with cols[i % 2]:
                        val = render_input_field(field, f"domain_{domain_id}")
                        # Only include non-None values
                        if val is not None: domain_values[field["id"]] = val
                        
                inputs_payload["domain_inputs"][domain_id] = domain_values

    st.markdown("<hr style='opacity:0.1'>", unsafe_allow_html=True)
    back, sim = st.columns([1, 4])
    if back.button("← Back"):
        st.session_state.sim_step = 1
        st.rerun()
        
    if sim.button("Run ROI Simulation", use_container_width=True, type="primary"):
        payload = {
            "use_case_description": st.session_state.form_data["use_case"],
            "selected_domains": st.session_state.form_data["selected_domains"],
            "universal_inputs": inputs_payload["universal_inputs"],
            "domain_inputs": inputs_payload["domain_inputs"]
        }
        with st.spinner("Analyzing data and generating financial projections..."):
            result = call_simulate_api(payload)
            if result.get("success"):
                st.session_state.simulation_result = result
                st.session_state.sim_step = 3
                st.rerun()
            else:
                st.error(f"Simulation failed: {result.get('error')}")

def step_3_results():
    if not st.session_state.simulation_result:
        st.session_state.sim_step = 1
        st.rerun()

    data = st.session_state.simulation_result.get("data", {})
    financial = data.get("financial_metrics", {})
    workforce = data.get("workforce_metrics", {})
    
    st.markdown(f"<div class='main-title'>Simulation Results</div>", unsafe_allow_html=True)
    
    # Executive Summary Card
    st.markdown(f"""
        <div class="glass-card" style="border-left: 5px solid #00C9FF;">
            <h4 style="margin:0; color:#00C9FF;">EXECUTIVE SUMMARY</h4>
            <p style="margin-top:10px; opacity:0.9; line-height:1.6;">{data.get('executive_summary', '')}</p>
        </div>
    """, unsafe_allow_html=True)

    # Financial Metric Cards
    st.markdown('<div class="theme-header">Financial Performance</div>', unsafe_allow_html=True)
    f1, f2, f3, f4 = st.columns(4)
    f_metrics = [
        ("ROI", f"{financial.get('roi_percentage', 0):.1f}%"),
        ("Payback", f"{financial.get('payback_months', 0):.1f} Mo"),
        ("Annual Savings", f"{financial.get('annual_gross_savings', 0):,.0f} MAD"),
        ("Cost Reduction", f"{financial.get('cost_reduction_percentage', 0):.1f}%")
    ]
    for i, (label, val) in enumerate(f_metrics):
        with [f1, f2, f3, f4][i]:
            st.markdown(f'<div class="result-card"><div style="font-size:1.4rem; opacity:0.6; margin-bottom:5px;">{label}</div><div class="result-value">{val}</div></div>', unsafe_allow_html=True)
    
    with st.expander("Detailed Financial Breakdown"):
        col1, col2 = st.columns(2)
        with col1:
            st.write("**Baseline (Pre-AI)**")
            st.write(f"- Annual OPEX: {financial.get('annual_opex_baseline', 0):,.0f} MAD")
            st.write(f"- TCO: {financial.get('tco_baseline', 0):,.0f} MAD")
        with col2:
            st.write("**Post-AI**")
            st.write(f"- Annual OPEX: {financial.get('annual_opex_postai', 0):,.0f} MAD")
            st.write(f"- TCO: {financial.get('tco_postai', 0):,.0f} MAD")
        
        st.write(f"- **Total Net Benefit**: {financial.get('total_net_benefit', 0):,.0f} MAD")
        if financial.get('npv'):
            st.write(f"- **NPV**: {financial.get('npv'):,.0f} MAD")
            st.write(f"- **NPV-Adjusted ROI**: {financial.get('npv_adjusted_roi', 0):.1f}%")
    
    # Workforce Metrics
    st.markdown('<div class="theme-header">Workforce Impact</div>', unsafe_allow_html=True)
    w1, w2, w3 = st.columns(3)
    with w1: st.markdown(f'<div class="result-card"><div style="font-size:1.4rem; opacity:0.6;">FTE Reallocation</div><div class="result-value">{workforce.get("fte_reallocation", 0)}</div></div>', unsafe_allow_html=True)
    with w2: st.markdown(f'<div class="result-card"><div style="font-size:1.4rem; opacity:0.6;">Efficiency Gain</div><div class="result-value">{workforce.get("fte_reduction_percentage", 0):.1f}%</div></div>', unsafe_allow_html=True)
    with w3: st.markdown(f'<div class="result-card"><div style="font-size:1.4rem; opacity:0.6;">Labor Savings</div><div class="result-value">{workforce.get("annual_labor_cost_savings", 0)/1000:,.0f}k</div></div>', unsafe_allow_html=True)

    # Recommendations
    recommendations = data.get("recommendations", [])
    if recommendations:
        st.markdown('<div class="theme-header">Recommendations</div>', unsafe_allow_html=True)
        st.markdown(f"""
            <div class="glass-card" style="border-left: 5px solid #92FE9D;">
                <ul style="margin:0; padding-left:20px;">
                    {''.join([f'<li style="margin-bottom:8px; opacity:0.9;">{rec}</li>' for rec in recommendations])}
                </ul>
            </div>
        """, unsafe_allow_html=True)

    # KPIs with enhanced rendering
    st.markdown('<div class="theme-header">Suggested KPIs & Next Steps</div>', unsafe_allow_html=True)
    kpis = data.get("suggested_kpis", [])
    session_id = data.get("session_id")
    
    if kpis:
        render_kpis(kpis, session_id)
    
    # Render form for pending KPIs
    render_pending_kpi_form()

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns([1, 4])
    if col1.button("← Adjust"):
        st.session_state.sim_step = 2
        st.rerun()
    if col2.button("Detailed Analysis & Charts", use_container_width=True, type="primary"):
        st.session_state.sim_step = 4
        st.rerun()

def step_4_analysis():
    st.markdown("<h2 style='text-align:center;'>Deep Dive Analysis</h2>", unsafe_allow_html=True)
    data = st.session_state.simulation_result["data"]
    financial = data["financial_metrics"]
    workforce = data.get("workforce_metrics", {})

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### TCO Comparison")
        categories = ['Baseline', 'Post-AI']
        baseline_tco = financial.get('tco_baseline', 0)
        postai_tco = financial.get('tco_postai', 0)
        
        fig_stacked = px.bar(
            x=categories,
            y=[baseline_tco, postai_tco],
            template="plotly_dark",
            labels={'x': '', 'y': 'Total Cost of Ownership (MAD)'},
            color=categories,
            color_discrete_map={'Baseline': '#FF6B6B', 'Post-AI': '#00C9FF'}
        )
        fig_stacked.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=False
        )
        fig_stacked.update_traces(marker_line_width=0)
        st.plotly_chart(fig_stacked, use_container_width=True)
    
    with c2:
        st.markdown("#### Workforce Impact Metrics")
        if workforce:
            wf_metrics = ['FTE Reallocation', 'Efficiency Gain %', 'Labor Savings (k)']
            wf_values = [
                workforce.get("fte_reallocation", 0),
                workforce.get("fte_reduction_percentage", 0),
                workforce.get("annual_labor_cost_savings", 0) / 1000
            ]
            fig_wf = px.bar(
                x=wf_metrics,
                y=wf_values,
                template="plotly_dark",
                labels={'x': '', 'y': 'Value'},
                color=wf_values,
                color_continuous_scale='Blues'
            )
            fig_wf.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', 
                plot_bgcolor='rgba(0,0,0,0)',
                showlegend=False
            )
            fig_wf.update_traces(marker_line_width=0)
            st.plotly_chart(fig_wf, use_container_width=True)
        else:
            st.info("No workforce metrics available")


    c3, c4 = st.columns(2)
    with c3:
        st.markdown("#### Cost vs Savings Analysis")
        # Scatter plot showing relationship between costs and savings
        cost_savings_data = pd.DataFrame({
            'Type': ['Baseline Cost', 'Post-AI Cost', 'Annual Savings', 'Net Benefit'],
            'Amount': [
                financial.get('annual_opex_baseline', 0),
                financial.get('annual_opex_postai', 0),
                financial.get('annual_gross_savings', 0),
                financial.get('total_net_benefit', 0)
            ],
            'Category': ['Cost', 'Cost', 'Savings', 'Savings']
        })
        fig_scatter = px.scatter(
            cost_savings_data,
            x='Type',
            y='Amount',
            size='Amount',
            color='Category',
            template="plotly_dark",
            labels={'x': '', 'y': 'Amount (MAD)'},
            color_discrete_map={'Cost': '#FF6B6B', 'Savings': '#92FE9D'},
            size_max=50
        )
        fig_scatter.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)',
            legend=dict(font=dict(color='white'))
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        
    
    with c4:
        st.markdown("#### Net Benefit Distribution")
        # histogram visualization of savings breakdown
        benefit_categories = ['Annual Savings', 'Cost Reduction', 'Total Net Benefit']
        benefit_values = [
            financial.get('annual_gross_savings', 0),
            financial.get('annual_gross_savings', 0) * (financial.get('cost_reduction_percentage', 0) / 100),
            financial.get('total_net_benefit', 0)
        ]
        fig_hist = px.bar(
            x=benefit_categories,
            y=benefit_values,
            template="plotly_dark",
            labels={'x': '', 'y': 'Amount (MAD)'},
            color=benefit_values,
            color_continuous_scale='Greens'
        )
        fig_hist.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=False
        )
        fig_hist.update_traces(marker_line_width=0)
        st.plotly_chart(fig_hist, use_container_width=True)


    c5, c6 = st.columns(2)
    with c5:
        st.markdown("#### Financial Metrics Comparison")
        metrics = ['ROI %', 'Cost Reduction %', 'Payback (Months)']
        metric_values = [
            financial.get('roi_percentage', 0),
            financial.get('cost_reduction_percentage', 0),
            financial.get('payback_months', 0)
        ]
        fig_hbar = px.bar(
            x=metric_values,
            y=metrics,
            orientation='h',
            template="plotly_dark",
            labels={'x': 'Value', 'y': ''},
            color=metric_values,
            color_continuous_scale='haline'
        )
        fig_hbar.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=False
        )
        st.plotly_chart(fig_hbar, use_container_width=True)

    
    with c6:
        st.markdown("#### Cumulative Savings Over Time (5 Years)")
        years = [f"Year {i}" for i in range(1, 6)]
        cumulative_savings = []
        annual_savings = financial.get('annual_gross_savings', 0)
        for i in range(1, 6):
            cumulative_savings.append(annual_savings * i)
        
        fig_area = px.area(
            x=years, 
            y=cumulative_savings, 
            template="plotly_dark", 
            labels={'x': '', 'y': 'Cumulative Savings (MAD)'}
        )
        fig_area.update_traces(
            fill='tonexty', 
            line_color="#00C9FF", 
            fillcolor="rgba(0, 201, 255, 0.3)"
        )
        fig_area.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)', 
            showlegend=False
        )
        st.plotly_chart(fig_area, use_container_width=True)
        



    st.markdown("---")
    col1, col2 = st.columns([1, 4])
    if col1.button("← Back"):
        st.session_state.sim_step = 3
        st.rerun()
    if col2.button("Start New Simulation", use_container_width=True):
        st.session_state.sim_step = 1
        st.session_state.simulation_result = None
        st.rerun()
    
    st.markdown("<br>", unsafe_allow_html=True)
    col3, col4 = st.columns([1, 4])
    if col4.button("Get in touch", use_container_width=True):
        contact_form_dialog()

# --- 4. DIALOGS ---
@st.dialog("Contact DXC Support Team")
def contact_form_dialog():
    # transparent background styling for the dialog
    st.markdown("""
        <style>
        div[role="dialog"] {
            background-color: rgba(248, 253, 253, 0.85) !important;
            backdrop-filter: blur(12px) !important;
            border: 1px solid rgba(255, 255, 255, 0.15) !important;
        }
        div[role="dialog"] > div {
            background-color: transparent !important;
        }
        div[role="dialog"] label,
        div[role="dialog"] p,
        div[role="dialog"] h3,
        div[role="dialog"] h1,
        div[role="dialog"] h2 {
            color: #043e44 !important;
        }
        div[role="dialog"] input,
        div[role="dialog"] textarea {
            background-color: rgba(255, 255, 255, 0.9) !important;
            color: #043e44 !important;
            border: 1px solid rgba(4, 62, 68, 0.2) !important;
        }
        div[role="dialog"] input:focus,
        div[role="dialog"] textarea:focus {
            border-color: rgba(4, 62, 68, 0.5) !important;
        }
        div[role="dialog"] button[data-testid="stBaseButton-primary"],
        div[role="dialog"] button[data-testid="stBaseButton-secondary"],
        div[role="dialog"] form button[type="submit"] {
            background-color: rgba(11, 244, 166, .1) !important;
            color: #FF4B4B !important;
            border: 1px solid rgba(11, 244, 166, .4) !important;
        }
        div[role="dialog"] button[data-testid="stBaseButton-primary"]:hover,
        div[role="dialog"] button[data-testid="stBaseButton-secondary"]:hover,
        div[role="dialog"] form button[type="submit"]:hover {
            background-color: rgba(11, 244, 166, .2) !important;
            border-color: rgba(11, 244, 166, .6) !important;
        }
        </style>
    """, unsafe_allow_html=True)
    st.markdown("<h3 style='color:#043e44; margin-bottom:10px;'>Fill out the form below to contact DXC</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color:#043e44; opacity:0.8;'>Please provide your information and describe your needs. Our support team will get back to you shortly.</p>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    with st.form("contact_form", clear_on_submit=False):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name *", placeholder="Enter your full name")
            email = st.text_input("Email Address *", placeholder="your.email@example.com")
        with col2:
            company = st.text_input("Company Name *", placeholder="Your company name")
            phone = st.text_input("Phone Number", placeholder="+212 XXX XXX XXX (optional)")
        
        description = st.text_area("Describe Your Need *", placeholder="Please describe your requirements, questions, or how we can help you...", height=150)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        submit_col, cancel_col = st.columns([1, 1])
        with submit_col:
            st.markdown('<div class="stButton_green">', unsafe_allow_html=True)
            submitted = st.form_submit_button("Submit Request", use_container_width=True, type='primary')
            st.markdown('</div>', unsafe_allow_html=True)
        with cancel_col:
            st.markdown('<div class="stButton_green">', unsafe_allow_html=True)
            cancelled = st.form_submit_button("Cancel", use_container_width=True, type='primary')
            st.markdown('</div>', unsafe_allow_html=True)
        
        if submitted:
            if name and email and company and description:
                st.success("✅ Thank you! Your request has been submitted. Our support team will contact you soon.")
                st.info("📧 You can also contact us directly using the information below.")
            else:
                st.error("⚠️ Please fill in all required fields (marked with *)")
        
        if cancelled:
            st.rerun()
    
    st.markdown("<hr style='border-color:rgba(4, 62, 68, 0.2); margin: 20px 0;'>", unsafe_allow_html=True)
    st.markdown("<h3 style='color:#043e44; margin-bottom:10px;'>📞 Direct Contact Information</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color:#043e44; opacity:0.8;'>You can also reach out to our support team directly:</p>", unsafe_allow_html=True)
    
    contact_info = [
        {
            "role": "General Support",
            "email": "support@dxc.com",
            "function": "For general inquiries, account questions, and basic support"
        },
        {
            "role": "Sales Team",
            "email": "sales@dxc.com",
            "function": "For new business opportunities, pricing, and partnership inquiries"
        },
        {
            "role": "Technical Support",
            "email": "tech.support@dxc.com",
            "function": "For technical issues, implementation support, and product questions"
        },
        {
            "role": "Customer Success",
            "email": "success@dxc.com",
            "function": "For existing customer support and ROI tracking assistance"
        }
    ]
    
    for contact in contact_info:
        st.markdown(f"""
        <div style='background-color:rgba(4, 62, 68, 0.1); padding:15px; border-radius:8px; margin:10px 0; border:1px solid rgba(4, 62, 68, 0.3);'>
            <strong style='color:#043e44; font-size:16px;'>{contact['role']}</strong><br>
            <a href='mailto:{contact['email']}' style='color:#043e44; text-decoration:none; font-size:14px; font-weight:500;'>{contact['email']}</a><br>
            <span style='color:#043e44; opacity:0.7; font-size:12px;'>{contact['function']}</span>
        </div>
        """, unsafe_allow_html=True)

# --- 6. MAIN ROUTER ---
def main():
    
    # Back to main page button
    if st.session_state.sim_step > 0:
        if st.button("← Back to Main Page", key="back_to_main"):
            st.session_state.sim_step = 0
            st.session_state.simulation_result = None
            st.rerun()
    
    st.markdown('<h1 class="main-title">ROI Intelligence Tool</h1>', unsafe_allow_html=True)
    
    render_wizard_bar()

    if st.session_state.sim_step == 0: step_0_landing()
    elif st.session_state.sim_step == 1: step_1_general()
    elif st.session_state.sim_step == 2: step_2_inputs()
    elif st.session_state.sim_step == 3: step_3_results()
    elif st.session_state.sim_step == 4: step_4_analysis()

    with st.sidebar:
        st.markdown("### Profile")
        st.info(f"**Domains:** {', '.join(st.session_state.form_data['selected_domains'])}")
        if st.button("Reset All Data"):
            st.session_state.clear()
            st.rerun()

if __name__ == "__main__":
    main()