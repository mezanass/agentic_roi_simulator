"""
ROI Simulator - Streamlit Frontend
Main application for simulating AI ROI with dynamic form inputs.
"""

import streamlit as st
import requests
from config import API_BASE_URL, DOMAINS, UNIVERSAL_INPUTS, DOMAIN_INPUTS


# Page configuration
st.set_page_config(
    page_title="ROI Simulator",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .stMetric {
        background: linear-gradient(135deg, #1e3a5f 0%, #2d5a87 100%);
        padding: 15px;
        border-radius: 10px;
    }
    .required-field::after {
        content: " *";
        color: #ff6b6b;
    }
    .success-box {
        padding: 20px;
        background: linear-gradient(135deg, #1a472a 0%, #2d6a4f 100%);
        border-radius: 10px;
        border-left: 4px solid #40c057;
    }
    .warning-box {
        padding: 20px;
        background: linear-gradient(135deg, #5c4813 0%, #7d621a 100%);
        border-radius: 10px;
        border-left: 4px solid #fcc419;
    }
    .pending-kpi {
        padding: 15px;
        background: #2d3748;
        border-radius: 8px;
        margin: 10px 0;
        border-left: 3px solid #f6ad55;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "simulation_result" not in st.session_state:
        st.session_state.simulation_result = None
    if "session_id" not in st.session_state:
        st.session_state.session_id = None
    if "pending_kpis" not in st.session_state:
        st.session_state.pending_kpis = []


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
    
    # Build label with required indicator
    label = f"{field_id}: {name}"
    if unit:
        label += f" ({unit})"
    if required:
        label += " *"
    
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
            step=1,
            key=key
        )
    else:
        return st.number_input(
            label,
            min_value=float(min_val) if min_val is not None else None,
            max_value=float(max_val) if max_val is not None else None,
            value=float(default) if default is not None else (float(min_val) if min_val is not None else 0.0),
            key=key
        )


def collect_universal_inputs() -> dict:
    """Collect all universal inputs from the form.
    
    Filters out None values (optional fields that user chose not to provide).
    """
    inputs = {}
    
    for group_name, fields in UNIVERSAL_INPUTS.items():
        with st.expander(f"📊 {group_name}", expanded=group_name == "A.1 Project Parameters"):
            cols = st.columns(2)
            for i, field in enumerate(fields):
                with cols[i % 2]:
                    value = render_input_field(field, "universal")
                    # Only include non-None values
                    if value is not None:
                        inputs[field["id"]] = value
    
    return inputs


def collect_domain_inputs(selected_domains: list) -> dict:
    """Collect domain-specific inputs based on selected domains.
    
    Filters out None values (optional fields that user chose not to provide).
    """
    domain_inputs = {}
    
    for domain_id in selected_domains:
        domain_fields = DOMAIN_INPUTS.get(domain_id, [])
        if not domain_fields:
            continue
            
        domain_name = next((d["name"] for d in DOMAINS if d["id"] == domain_id), domain_id)
        
        with st.expander(f"🏷️ {domain_id}: {domain_name}", expanded=True):
            domain_values = {}
            cols = st.columns(2)
            for i, field in enumerate(domain_fields):
                with cols[i % 2]:
                    value = render_input_field(field, f"domain_{domain_id}")
                    # Only include non-None values
                    if value is not None:
                        domain_values[field["id"]] = value
            
            if domain_values:
                domain_inputs[domain_id] = domain_values
    
    return domain_inputs


def call_simulate_api(payload: dict) -> dict:
    """Call the /simulate API endpoint."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/roi/simulate",
            json=payload,
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": str(e)}


def call_calculate_kpi_api(session_id: str, additional_inputs: dict) -> dict:
    """Call the /calculate-kpi API endpoint with the session ID from previous simulation."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/roi/calculate-kpi",
            json={
                "session_id": session_id,
                "additional_inputs": additional_inputs
            },
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": str(e)}


def render_financial_metrics(metrics: dict):
    """Display financial metrics in a nice layout."""
    st.subheader("💰 Financial Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("ROI", f"{metrics.get('roi_percentage', 0):.1f}%")
    with col2:
        st.metric("Payback Period", f"{metrics.get('payback_months', 0):.1f} months")
    with col3:
        st.metric("Annual Savings", f"{metrics.get('annual_gross_savings', 0):,.0f} MAD")
    with col4:
        st.metric("Cost Reduction", f"{metrics.get('cost_reduction_percentage', 0):.1f}%")
    
    with st.expander("📈 Detailed Financial Breakdown"):
        col1, col2 = st.columns(2)
        with col1:
            st.write("**Baseline (Pre-AI)**")
            st.write(f"- Annual OPEX: {metrics.get('annual_opex_baseline', 0):,.0f} MAD")
            st.write(f"- TCO: {metrics.get('tco_baseline', 0):,.0f} MAD")
        with col2:
            st.write("**Post-AI**")
            st.write(f"- Annual OPEX: {metrics.get('annual_opex_postai', 0):,.0f} MAD")
            st.write(f"- TCO: {metrics.get('tco_postai', 0):,.0f} MAD")
        
        st.write(f"- **Total Net Benefit**: {metrics.get('total_net_benefit', 0):,.0f} MAD")
        if metrics.get('npv'):
            st.write(f"- **NPV**: {metrics.get('npv'):,.0f} MAD")
            st.write(f"- **NPV-Adjusted ROI**: {metrics.get('npv_adjusted_roi', 0):.1f}%")


def render_workforce_metrics(metrics: dict):
    """Display workforce metrics."""
    st.subheader("👥 Workforce Metrics")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("FTE Reallocation", f"{metrics.get('fte_reallocation', 0)}")
    with col2:
        st.metric("FTE Reduction", f"{metrics.get('fte_reduction_percentage', 0):.1f}%")
    with col3:
        st.metric("Labor Cost Savings", f"{metrics.get('annual_labor_cost_savings', 0):,.0f} MAD/year")


def render_kpis(kpis: list, session_id: str = None):
    """Display KPIs with pending/calculated status."""
    st.subheader("📊 Suggested KPIs")
    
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
    st.subheader("📝 Complete Pending KPIs")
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
            
            if input_def:
                value = render_input_field(input_def, "missing")
            else:
                value = st.number_input(missing_label, key=f"missing_{input_id}")
            
            additional_values[input_id] = value
        
        submitted = st.form_submit_button("🔄 Calculate KPIs", type="primary")
        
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
                    for kpi in calculated_kpis:
                        if kpi.get("status") == "calculated":
                            st.write(f"**{kpi['name']}**: {kpi.get('calculated_value', 'N/A'):,.2f}")
                    
                    # Show updated executive summary if available
                    if result.get("executive_summary"):
                        st.markdown("### 📋 Updated Executive Summary")
                        st.write(result["executive_summary"])
                    
                    # Clear pending state
                    st.session_state.pending_kpis = []
                    st.session_state.session_id = None
                else:
                    st.error(f"❌ Error: {result.get('error', 'Unknown error')}")


def render_results(result: dict):
    """Render the full simulation results."""
    data = result.get("data", {})
    
    # Executive Summary
    st.markdown("### 📋 Executive Summary")
    st.markdown(f"""
    <div class="success-box">
        {data.get('executive_summary', 'No summary available.')}
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Validation
    validation = data.get("validation", {})
    if validation.get("warnings"):
        for warning in validation["warnings"]:
            st.warning(f"⚠️ {warning}")
    
    # Financial Metrics
    financial = data.get("financial_metrics", {})
    if financial:
        render_financial_metrics(financial)
    
    st.markdown("---")
    
    # Workforce Metrics
    workforce = data.get("workforce_metrics", {})
    if workforce:
        render_workforce_metrics(workforce)
    
    st.markdown("---")
    
    # KPIs
    kpis = data.get("suggested_kpis", [])
    session_id = data.get("session_id")
    if kpis:
        render_kpis(kpis, session_id)
    
    # Recommendations
    recommendations = data.get("recommendations", [])
    if recommendations:
        st.markdown("---")
        st.subheader("💡 Recommendations")
        for rec in recommendations:
            st.write(f"• {rec}")


def main():
    """Main application entry point."""
    init_session_state()
    
    # Header
    st.title("🎯 AI ROI Simulator")
    st.markdown("Calculate the Return on Investment for your AI implementation project.")
    
    # Sidebar for domain selection
    with st.sidebar:
        st.header("🏢 Domain Selection")
        st.markdown("Select the business domains relevant to your AI project:")
        
        selected_domains = st.multiselect(
            "Select Domains",
            options=[d["id"] for d in DOMAINS],
            format_func=lambda x: f"{x}: {next((d['name'] for d in DOMAINS if d['id'] == x), x)}",
            default=["D1"],
            help="Choose one or more domains that your AI project will impact"
        )
        
        # Show domain descriptions
        if selected_domains:
            st.markdown("---")
            st.markdown("**Selected Domains:**")
            for domain_id in selected_domains:
                domain = next((d for d in DOMAINS if d["id"] == domain_id), None)
                if domain:
                    st.markdown(f"**{domain_id}**: {domain['description']}")
    
    # Main form
    st.header("📝 Simulation Inputs")
    
    # Use case description
    use_case = st.text_area(
        "Use Case Description *",
        placeholder="Describe your AI implementation use case in at least 20 characters...",
        help="Provide a detailed description of the AI project you want to simulate (minimum 20 characters)",
        height=100
    )
    
    if len(use_case) < 20 and use_case:
        st.warning(f"⚠️ Description must be at least 20 characters ({len(use_case)}/20)")
    
    # Universal Inputs
    st.subheader("📊 Universal Inputs")
    universal_inputs = collect_universal_inputs()
    
    # Domain-specific Inputs
    if selected_domains:
        st.subheader("🏷️ Domain-Specific Inputs")
        domain_inputs = collect_domain_inputs(selected_domains)
    else:
        domain_inputs = {}
    
    st.markdown("---")
    
    # Simulate button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        simulate_clicked = st.button(
            "🚀 Run Simulation",
            type="primary",
            use_container_width=True
        )
    
    if simulate_clicked:
        # Validation
        if len(use_case) < 20:
            st.error("❌ Use case description must be at least 20 characters.")
            return
        
        if not selected_domains:
            st.error("❌ Please select at least one domain.")
            return
        
        # Build payload
        payload = {
            "use_case_description": use_case,
            "selected_domains": selected_domains,
            "universal_inputs": universal_inputs,
        }
        
        if domain_inputs:
            payload["domain_inputs"] = domain_inputs
        
        # Call API
        with st.spinner("🔄 Running simulation... This may take a moment."):
            result = call_simulate_api(payload)
        
        if result.get("success"):
            st.session_state.simulation_result = result
            st.success("✅ Simulation completed successfully!")
        else:
            st.error(f"❌ Simulation failed: {result.get('error', 'Unknown error')}")
            st.session_state.simulation_result = None
    
    # Display results
    if st.session_state.simulation_result:
        st.markdown("---")
        st.header("📊 Simulation Results")
        render_results(st.session_state.simulation_result)
        
        # Render pending KPI form if needed
        render_pending_kpi_form()


if __name__ == "__main__":
    main()
