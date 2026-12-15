from datetime import date

import streamlit as st

# ============================================================
# PAGE CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="ARAT | Argo Recovery Assessment Tool",
    page_icon="🌊",
    layout="wide"
)


# ============================================================
# ARAT VISUAL DESIGN SYSTEM — presentation only
# ============================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

    :root {
        --arat-navy: #102A43;
        --arat-blue: #176B87;
        --arat-teal: #25A6A1;
        --arat-ink: #243B53;
        --arat-muted: #627D98;
        --arat-line: #D9E2EC;
        --arat-surface: #FFFFFF;
        --arat-canvas: #F4F7FA;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        color: var(--arat-ink);
    }
    .stApp { background: var(--arat-canvas); }
    [data-testid="stHeader"] { background: rgba(244,247,250,0.92); }
    [data-testid="stToolbar"] { right: 1.5rem; }
    .block-container {
        max-width: 1440px;
        padding-top: 2.0rem;
        padding-bottom: 4rem;
        padding-left: 3rem;
        padding-right: 3rem;
    }

    h1, h2, h3, h4 {
        font-family: 'Manrope', sans-serif !important;
        color: var(--arat-navy) !important;
        letter-spacing: -0.025em;
    }
    h1 { font-weight: 800 !important; font-size: 2.15rem !important; }
    h2 { font-weight: 750 !important; font-size: 1.55rem !important; }
    h3 { font-weight: 700 !important; font-size: 1.18rem !important; }
    p, label, .stCaption { color: var(--arat-ink); }
    [data-testid="stCaptionContainer"] p { color: var(--arat-muted); font-size: 0.88rem; }

    /* Brand header */
    [data-testid="stMainBlockContainer"] > div:first-child h1 {
        margin-bottom: 0.05rem;
    }
    [data-testid="stMainBlockContainer"] > div:first-child h1 + div h3 {
        color: var(--arat-muted) !important;
        font-family: 'DM Sans', sans-serif !important;
        font-size: 0.98rem !important;
        font-weight: 500 !important;
        letter-spacing: 0.015em;
    }

    /* Sidebar navigation */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #102A43 0%, #163B56 100%);
        border-right: 1px solid rgba(255,255,255,0.08);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p { color: #F0F6FA !important; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        color: #D9E8F0 !important;
        padding: 0.35rem 0.45rem;
        border-radius: 8px;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
        background: rgba(37,166,161,0.20);
        color: #FFFFFF !important;
        font-weight: 700;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] { gap: 0.35rem; }

    /* Inputs */
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stDateInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 9px;
        color: var(--arat-ink);
    }
    [data-testid="stTextInput"] input:focus,
    [data-testid="stNumberInput"] input:focus,
    [data-testid="stTextArea"] textarea:focus {
        border-color: var(--arat-teal);
        box-shadow: 0 0 0 1px var(--arat-teal);
    }
    [data-testid="stWidgetLabel"] p {
        color: #334E68 !important;
        font-weight: 600;
        font-size: 0.88rem;
    }

    /* Buttons */
    .stButton > button, .stFormSubmitButton > button {
        border-radius: 9px;
        min-height: 2.65rem;
        font-weight: 700;
        border: 1px solid var(--arat-blue);
        transition: all 0.15s ease-in-out;
    }
    .stButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {
        background: var(--arat-blue);
        color: white;
        border-color: var(--arat-blue);
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover {
        border-color: var(--arat-teal);
        color: var(--arat-teal);
    }

    /* Metrics and information panels */
    [data-testid="stMetric"] {
        background: var(--arat-surface);
        border: 1px solid var(--arat-line);
        border-radius: 12px;
        padding: 1rem 1.1rem;
        box-shadow: 0 2px 8px rgba(16,42,67,0.035);
    }
    [data-testid="stMetricLabel"] p {
        color: var(--arat-muted) !important;
        font-weight: 600;
        font-size: 0.82rem;
    }
    [data-testid="stMetricValue"] {
        color: var(--arat-navy);
        font-family: 'Manrope', sans-serif;
        font-weight: 800;
    }
    [data-testid="stAlert"] { border-radius: 11px; border-width: 1px; }

    /* Tables, separators and content rhythm */
    [data-testid="stMarkdownContainer"] table {
        border-collapse: separate;
        border-spacing: 0;
        overflow: hidden;
        border: 1px solid var(--arat-line);
        border-radius: 10px;
        background: white;
    }
    [data-testid="stMarkdownContainer"] th {
        background: #EAF1F6;
        color: var(--arat-navy);
        font-weight: 700;
    }
    [data-testid="stMarkdownContainer"] td,
    [data-testid="stMarkdownContainer"] th {
        padding: 0.72rem 0.8rem;
        border-bottom: 1px solid #E8EEF3;
    }
    hr { border-color: var(--arat-line); margin-top: 1.5rem; margin-bottom: 1.5rem; }
    [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] {
        scroll-margin-top: 1rem;
    }

    @media (max-width: 900px) {
        .block-container { padding-left: 1.2rem; padding-right: 1.2rem; }
        h1 { font-size: 1.8rem !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# HEADER AND NAVIGATION
# ============================================================
st.title("🌊 ARAT")
st.subheader("Argo Recovery Assessment Tool")

# Partner-adjustable residual value defaults (percent of original purchase price).
# These values persist while the app session remains active.
st.session_state.setdefault("residual_core_pct", 1.0)
st.session_state.setdefault("residual_bgc_pct", 1.5)
st.session_state.setdefault("residual_deep_pct", 2.0)

# Partner-adjustable RFVI subsystem weights (ARAT v1.0 defaults).
_rfvi_defaults = {
    "weight_hull": 0.20,
    "weight_buoyancy": 0.10,
    "weight_hydraulics": 0.10,
    "weight_battery": 0.10,
    "weight_telemetry": 0.15,
    "weight_ctd": 0.15,
    "weight_bgc": 0.10,
}
for _key, _value in _rfvi_defaults.items():
    st.session_state.setdefault(_key, _value)

# Partner-adjustable RFF scoring mappings (ARAT v1.0 defaults).
_rff_defaults = {
    "rff_manufacturer_full": 1.0,
    "rff_manufacturer_limited": 0.6,
    "rff_manufacturer_none": 0.2,
    "rff_calibration_yes": 1.0,
    "rff_calibration_limited": 0.7,
    "rff_calibration_no": 0.3,
    "rff_spares_yes": 1.0,
    "rff_spares_partial": 0.6,
    "rff_spares_no": 0.2,
    "rff_repair_high": 1.0,
    "rff_repair_medium": 0.6,
    "rff_repair_low": 0.3,
}
for _key, _value in _rff_defaults.items():
    st.session_state.setdefault(_key, _value)


def _sync_parameter_state(widget_key, parameter_key):
    """Copy a page-specific widget value into durable application state."""
    st.session_state[parameter_key] = st.session_state[widget_key]


def _prepare_parameter_widget(parameter_key):
    """Restore widget state from durable state after page navigation."""
    widget_key = f"_ui_{parameter_key}"
    if widget_key not in st.session_state:
        st.session_state[widget_key] = st.session_state[parameter_key]
    return widget_key


def _refresh_saved_results_from_parameters():
    """Refresh cached Results using the latest applied RFVI/RFF parameters."""
    results = st.session_state.get("arat_results")
    if not results:
        return

    required_fields = (
        "subsystem_scores",
        "manufacturer_support",
        "calibration_available",
        "spare_parts_available",
        "repair_feasibility",
    )
    if any(field not in results for field in required_fields):
        return

    weights = [
        st.session_state["weight_hull"],
        st.session_state["weight_buoyancy"],
        st.session_state["weight_hydraulics"],
        st.session_state["weight_battery"],
        st.session_state["weight_telemetry"],
        st.session_state["weight_ctd"],
        st.session_state["weight_bgc"],
    ]
    scores = results["subsystem_scores"]
    if sum(weights) > 0:
        weighted_score = sum(score * weight for score, weight in zip(scores, weights))
        rfvi = (weighted_score / sum(weights)) / 5 * 100
        results["rfvi"] = rfvi

    manufacturer_score = {
        "Full": st.session_state["rff_manufacturer_full"],
        "Limited": st.session_state["rff_manufacturer_limited"],
        "None": st.session_state["rff_manufacturer_none"],
    }[results["manufacturer_support"]]
    calibration_score = {
        "Yes": st.session_state["rff_calibration_yes"],
        "Limited": st.session_state["rff_calibration_limited"],
        "No": st.session_state["rff_calibration_no"],
    }[results["calibration_available"]]
    spare_parts_score = {
        "Yes": st.session_state["rff_spares_yes"],
        "Partial": st.session_state["rff_spares_partial"],
        "No": st.session_state["rff_spares_no"],
    }[results["spare_parts_available"]]
    repair_score = {
        "High": st.session_state["rff_repair_high"],
        "Medium": st.session_state["rff_repair_medium"],
        "Low": st.session_state["rff_repair_low"],
    }[results["repair_feasibility"]]

    rff = (manufacturer_score + calibration_score + spare_parts_score + repair_score) / 4 * 100
    results["rff"] = rff
    results["residual_technical_value"] = (
        results["current_replacement_cost"]
        * (results["rfvi"] / 100)
        * (results["ruf"] / 100)
        * (rff / 100)
    )
    st.session_state["arat_results"] = results


st.sidebar.title("ARAT Navigation")
page = st.sidebar.radio(
    "Go to",
    ["Assessment", "Results", "Methodology", "Parameters & Reference Data"]
)

# ============================================================
# ASSESSMENT
# ============================================================
if page == "Assessment":

    st.info(
        "Enter the information available for the recovered float. "
        "Once the assessment inputs are complete, open Results to view "
        "the technical and economic evaluation."
    )

    # FLOAT IDENTIFICATION
    st.header("Float Identification")
    st.caption("Basic information about the recovered Argo float.")

    col1, col2 = st.columns(2)

    with col1:
        float_id = st.text_input("Float ID", value="6901249")
        recovery_date = st.date_input(
            "Recovery Date",
            value=date(2022, 7, 20)
        )
        recovery_location = st.text_input(
            "Recovery Location",
            value="North Atlantic Ocean"
        )
        technical_status = st.text_input(
            "Current Technical Status",
            value="Operational with minor issues"
        )

    with col2:
        replacement_cost = st.number_input(
            "Current Replacement Cost (€)",
            min_value=0.0,
            value=50000.0,
            step=100.0
        )
        purchase_price = st.number_input(
            "Purchase Price Back Then (€)",
            min_value=0.0,
            value=30000.0,
            step=100.0
        )

    st.divider()

    # OPERATION INFORMATION
    st.header("Operation Information")
    st.caption("Operational lifetime and mission capacity.")

    col1, col2, col3 = st.columns(3)

    with col1:
        age = st.number_input(
            "Age (years)",
            min_value=0.0,
            value=3.0,
            step=0.1
        )

    with col2:
        useful_life = st.number_input(
            "Estimated Useful Life (years)",
            min_value=0.1,
            value=4.77,
            step=0.1
        )

    with col3:
        operational_capacity = st.number_input(
            "Expected Operational Capacity (cycles)",
            min_value=1,
            value=300,
            step=1
        )

    st.divider()

    # OPERATIONAL HISTORY
    st.header("Operational History")
    st.caption("Operational record and mission characteristics.")

    col1, col2 = st.columns(2)

    with col1:
        maximum_profile_depth = st.number_input(
            "Maximum Profile Depth (m)",
            min_value=0,
            value=2000,
            step=100
        )
        completed_cycles = st.number_input(
            "Completed Cycles",
            min_value=0,
            value=20,
            step=1
        )
        mission_type = st.selectbox(
            "Mission Type",
            options=["Core", "BGC", "Deep"],
            index=1
        )

    with col2:
        maximum_depth = st.number_input(
            "Maximum Depth (m)",
            min_value=0,
            value=2000,
            step=100
        )
        known_anomalies = st.text_area("Known Anomalies", value="None")

    st.divider()

    # SUBSYSTEM ASSESSMENT
    st.header("Subsystem Assessment")
    st.caption(
        "Assess the current condition of each subsystem. "
        "Select a score from 0 (non-functional) to 5 (fully functional)."
    )

    score_options = [0, 1, 2, 3, 4, 5]
    score_labels = {
        0: "0 — Non-functional",
        1: "1 — Very poor",
        2: "2 — Poor",
        3: "3 — Fair",
        4: "4 — Good",
        5: "5 — Fully functional",
    }

    col1, col2 = st.columns(2)

    with col1:
        hull_score = st.selectbox(
            "Hull / Pressure Case",
            options=score_options,
            index=3,
            format_func=lambda score: score_labels[score]
        )
        buoyancy_score = st.selectbox(
            "Buoyancy System",
            options=score_options,
            index=5,
            format_func=lambda score: score_labels[score]
        )
        hydraulics_score = st.selectbox(
            "Hydraulics",
            options=score_options,
            index=5,
            format_func=lambda score: score_labels[score]
        )
        battery_score = st.selectbox(
            "Battery System",
            options=score_options,
            index=5,
            format_func=lambda score: score_labels[score]
        )

    with col2:
        telemetry_score = st.selectbox(
            "Telemetry & Electronics",
            options=score_options,
            index=3,
            format_func=lambda score: score_labels[score]
        )
        ctd_score = st.selectbox(
            "CTD Sensor",
            options=score_options,
            index=5,
            format_func=lambda score: score_labels[score]
        )
        bgc_score = st.selectbox(
            "BGC Sensors",
            options=score_options,
            index=5,
            format_func=lambda score: score_labels[score]
        )
        documentation_score = st.selectbox(
            "Documentation & Traceability",
            options=score_options,
            index=3,
            format_func=lambda score: score_labels[score]
        )

    # RFVI CALCULATION (displayed exclusively on the Results page)

    subsystem_scores = [
        hull_score,
        buoyancy_score,
        hydraulics_score,
        battery_score,
        telemetry_score,
        ctd_score,
        bgc_score,
    ]

    # Partner-adjustable weights configured in Parameters & Reference Data.
    subsystem_weights = [
        st.session_state["weight_hull"],
        st.session_state["weight_buoyancy"],
        st.session_state["weight_hydraulics"],
        st.session_state["weight_battery"],
        st.session_state["weight_telemetry"],
        st.session_state["weight_ctd"],
        st.session_state["weight_bgc"],
    ]

    weighted_score = sum(
        score * weight
        for score, weight in zip(subsystem_scores, subsystem_weights)
    )
    rfvi = (weighted_score / sum(subsystem_weights)) / 5 * 100

    # RUF CALCULATION (displayed exclusively on the Results page)

    if useful_life > 0 and operational_capacity > 0:
        ruf = 100 - (
            (min(age, useful_life) / useful_life) * 50
            + (min(completed_cycles, operational_capacity) / operational_capacity) * 50
        )
    else:
        ruf = None

    # REFURBISHMENT ASSESSMENT
    st.header("Refurbishment Assessment")
    st.caption("Assess the availability and feasibility of restoring the float.")

    col1, col2 = st.columns(2)

    with col1:
        manufacturer_support = st.selectbox(
            "Manufacturer Support",
            options=["Full", "Limited", "None"],
            index=2
        )
        calibration_available = st.selectbox(
            "Calibration Available",
            options=["Yes", "Limited", "No"],
            index=0
        )

    with col2:
        spare_parts_available = st.selectbox(
            "Spare Parts Available",
            options=["Yes", "Partial", "No"],
            index=0
        )
        repair_feasibility = st.selectbox(
            "Repair Feasibility",
            options=["High", "Medium", "Low"],
            index=1
        )

    # RFF CALCULATION (displayed exclusively on the Results page)

    manufacturer_score = {
        "Full": st.session_state["rff_manufacturer_full"],
        "Limited": st.session_state["rff_manufacturer_limited"],
        "None": st.session_state["rff_manufacturer_none"],
    }[manufacturer_support]

    calibration_score = {
        "Yes": st.session_state["rff_calibration_yes"],
        "Limited": st.session_state["rff_calibration_limited"],
        "No": st.session_state["rff_calibration_no"],
    }[calibration_available]

    spare_parts_score = {
        "Yes": st.session_state["rff_spares_yes"],
        "Partial": st.session_state["rff_spares_partial"],
        "No": st.session_state["rff_spares_no"],
    }[spare_parts_available]

    repair_score = {
        "High": st.session_state["rff_repair_high"],
        "Medium": st.session_state["rff_repair_medium"],
        "Low": st.session_state["rff_repair_low"],
    }[repair_feasibility]

    rff = (
        (manufacturer_score + calibration_score + spare_parts_score + repair_score)
        / 4
        * 100
    )

    # RECOMMENDED RECOVERY PATHWAY (displayed exclusively on Results)

    technical_subsystem_scores = [
        hull_score,
        buoyancy_score,
        hydraulics_score,
        battery_score,
        telemetry_score,
        ctd_score,
        bgc_score,
    ]

    # Documentation & Traceability is intentionally excluded.
    if min(technical_subsystem_scores) >= 3:
        recovery_pathway = "Redeploy"
        pathway_explanation = (
            "All seven technical subsystem scores are equal to or above 3."
        )
    elif (
        manufacturer_support == "None"
        or calibration_available == "No"
        or spare_parts_available == "No"
        or repair_feasibility == "Low"
    ):
        recovery_pathway = "Retire"
        pathway_explanation = (
            "At least one technical subsystem score is below 3, and "
            "refurbishment is not considered viable under the ARAT v1.0 criteria."
        )
    else:
        recovery_pathway = "Refurbish"
        pathway_explanation = (
            "At least one technical subsystem score is below 3, but "
            "refurbishment remains viable under the ARAT v1.0 criteria."
        )

    # RESIDUAL TECHNICAL VALUE CALCULATION (displayed exclusively on Results)

    residual_technical_value = (
        replacement_cost * (rfvi / 100) * (ruf / 100) * (rff / 100)
        if ruf is not None else None
    )

    # BOOK VALUE CALCULATION (displayed exclusively on Results)

    # Select the partner-configurable residual percentage for the float mission type.
    residual_percentages = {
        "Core": st.session_state["residual_core_pct"],
        "BGC": st.session_state["residual_bgc_pct"],
        "Deep": st.session_state["residual_deep_pct"],
    }
    residual_value_rate = residual_percentages[mission_type]
    residual_value = purchase_price * (residual_value_rate / 100)

    if useful_life > 0 and purchase_price > 0:
        book_value = purchase_price * (
            (residual_value / purchase_price) ** (age / useful_life)
        )
        # CUSTOMS AND IMPORT INPUT: the tax rate is an input, not a result.
        st.divider()
        st.header("Import Information")
        st.caption(
            "Specify the applicable tax rate for the relevant import case."
        )

        applicable_tax_rate = st.number_input(
            "Applicable Tax Rate (%)",
            min_value=0.0,
            max_value=100.0,
            value=20.0,
            step=0.5
        )

        estimated_import_charges = book_value * (applicable_tax_rate / 100)

    else:
        book_value = None
        applicable_tax_rate = 20.0
        estimated_import_charges = None

    # SAVE CURRENT ASSESSMENT FOR THE RESULTS PAGE
    # Values are stored after every Assessment-page rerun, so Results
    # displays the latest assessment without recalculating any indicator.
    st.session_state["arat_results"] = {
        "float_id": float_id,
        "recovery_date": recovery_date,
        "recovery_location": recovery_location,
        "technical_status": technical_status,
        "mission_type": mission_type,
        "age": age,
        "completed_cycles": completed_cycles,
        "maximum_profile_depth": maximum_profile_depth,
        "maximum_depth": maximum_depth,
        "rfvi": rfvi,
        "ruf": ruf,
        "rff": rff,
        "recovery_pathway": recovery_pathway,
        "pathway_explanation": pathway_explanation,
        "residual_technical_value": residual_technical_value,
        "book_value": book_value if purchase_price > 0 and useful_life > 0 else None,
        "applicable_tax_rate": applicable_tax_rate if purchase_price > 0 and useful_life > 0 else None,
        "estimated_import_charges": estimated_import_charges if purchase_price > 0 and useful_life > 0 else None,
        "current_replacement_cost": replacement_cost,
        "purchase_price": purchase_price,
        "residual_value_rate": residual_value_rate,
        "residual_value": residual_value,
        # Keep the source assessment inputs so Results can be refreshed
        # immediately when partner-adjustable RFVI/RFF parameters change.
        "subsystem_scores": subsystem_scores,
        "manufacturer_support": manufacturer_support,
        "calibration_available": calibration_available,
        "spare_parts_available": spare_parts_available,
        "repair_feasibility": repair_feasibility,
    }

elif page == "Results":
    st.header("Assessment Results")
    st.caption("Summary of the latest assessment entered in the Assessment section.")

    results = st.session_state.get("arat_results")

    if results is None:
        st.info("No assessment is available yet. Open Assessment and enter the float information first.")
    else:
        # FLOAT SUMMARY
        st.subheader("Float Summary")
        info_col1, info_col2, info_col3 = st.columns(3)
        info_col1.metric("Float ID", results["float_id"] or "Not specified")
        info_col2.metric("Recovery Date", results["recovery_date"].strftime("%d %b %Y"))
        info_col3.metric("Mission Type", results["mission_type"] or "Not specified")

        st.write(f"**Recovery Location:** {results['recovery_location'] or 'Not specified'}")
        st.write(f"**Current Technical Status:** {results['technical_status'] or 'Not specified'}")
        st.write(
            f"**Operational History:** {results['age']:.2f} years · "
            f"{results['completed_cycles']} completed cycles · "
            f"Maximum profile depth: {results['maximum_profile_depth']:,} m · "
            f"Maximum depth: {results['maximum_depth']:,} m"
        )

        st.divider()

        # TECHNICAL INDICATORS
        st.subheader("Technical Assessment")
        metric_col1, metric_col2, metric_col3 = st.columns(3)
        metric_col1.metric("RFVI", f"{results['rfvi']:.2f}%")
        metric_col2.metric(
            "RUF", f"{results['ruf']:.2f}%" if results["ruf"] is not None else "Not available"
        )
        metric_col3.metric("RFF", f"{results['rff']:.2f}%")

        st.divider()

        # RECOVERY PATHWAY
        st.subheader("Recommended Recovery Pathway")
        pathway = results["recovery_pathway"]
        if pathway == "Redeploy":
            st.success(f"🟢 **{pathway.upper()}**")
        elif pathway == "Refurbish":
            st.warning(f"🟠 **{pathway.upper()}**")
        else:
            st.error(f"🔴 **{pathway.upper()}**")
        st.caption(results["pathway_explanation"])
        st.info(
            "**Important – Interpretation of the Recommended Recovery Pathway**\n\n"
            "This recommendation is generated using a separate rule-based assessment of "
            "technical subsystem condition and refurbishment feasibility. It is not derived "
            "from the calculated RFVI, RUF or RFF percentages, and it does not account for "
            "economic viability, residual technical value, book value or potential import costs. "
            "The underlying technical and refurbishment inputs may also contribute to other "
            "indicators, but the pathway is determined independently from their calculated values.\n\n"
            "Therefore, the pathway should not be interpreted as an overall decision on whether "
            "recovery is worthwhile. Review all technical and economic indicators together and "
            "apply your own operational and economic judgement before making a final decision."
        )

        st.divider()

        # ECONOMIC INDICATORS
        st.subheader("Economic Assessment")
        econ_col1, econ_col2 = st.columns(2)
        econ_col1.metric(
            "Residual Technical Value",
            f"€{results['residual_technical_value']:,.2f}"
            if results["residual_technical_value"] is not None else "Not available"
        )
        st.caption(
            f"Book Value residual assumption: {results['residual_value_rate']:.2f}% "
            f"of original purchase price (€{results['residual_value']:,.2f})."
        )
        if results["book_value"] is not None:
            econ_col2.metric("Book Value", f"€{results['book_value']:,.2f}")
        else:
            econ_col2.metric("Book Value", "Not available")

        import_col1, import_col2 = st.columns(2)
        import_col1.metric(
            "Applicable Tax Rate",
            f"{results['applicable_tax_rate']:.2f}%"
            if results["applicable_tax_rate"] is not None else "Not available"
        )
        import_col2.metric(
            "Estimated Import Charges",
            f"€{results['estimated_import_charges']:,.2f}"
            if results["estimated_import_charges"] is not None else "Not available"
        )

        st.caption(
            f"Current Replacement Cost: €{results['current_replacement_cost']:,.2f} · "
            f"Original Purchase Price: €{results['purchase_price']:,.2f}"
        )

        st.divider()
        st.caption(
            "This page summarizes the latest values calculated in Assessment. "
            "To modify the assessment, return to the Assessment section."
        )

elif page == "Methodology":
    st.header("Methodology")
    st.caption(
        "This section presents the definitions and decision logic documented "
        "in the ARAT v1.0 workbook."
    )

    st.subheader("1. Residual Functional Value Index (RFVI)")
    st.markdown(
        "Measures the overall functional condition of the recovered float based "
        "on the assessment of its seven technical subsystems. The RFVI is "
        "calculated as a weighted average of their assessment scores (0–5), "
        "with each subsystem assigned a predefined weight according to its "
        "relative importance. The result is normalised to a 0–100 scale, where "
        "100 represents a fully functional float. **Documentation & Traceability "
        "does not contribute to the RFVI** and is retained solely as a qualitative "
        "assessment of the availability of ownership, deployment, technical and "
        "logistical records."
    )

    st.divider()
    st.subheader("2. Residual Usage Factor (RUF)")
    st.markdown(
        "Estimates the remaining operational usability of the float based on its "
        "age and completed profiling cycles. The two parameters are combined to "
        "produce a 0–100 index, where higher values indicate greater remaining "
        "operational usability."
    )

    st.divider()
    st.subheader("3. Refurbishment Feasibility Factor (RFF)")
    st.markdown(
        "Measures refurbishment feasibility based on four criteria: manufacturer "
        "support, calibration availability, spare-parts availability and repair "
        "feasibility. Each categorical response is assigned a predefined "
        "numerical value, and the average is normalised to a 0–100 scale. Higher "
        "values indicate greater refurbishment feasibility."
    )

    st.divider()
    st.subheader("4. Residual Technical Value (€)")
    st.markdown(
        "Estimates the remaining technical value of the recovered float based "
        "on its condition, usability and refurbishment potential. The value is "
        "calculated by combining the Current Replacement Cost with the three "
        "assessment indices:"
    )
    st.latex(
        r"\text{Residual Technical Value} = "
        r"\text{Replacement Cost} \times \text{RFVI} "
        r"\times \text{RUF} \times \text{RFF}"
    )
    st.markdown(
        "RFVI, RUF and RFF are expressed as fractions of 100. This produces a "
        "value that decreases when the float has poorer technical condition, "
        "greater operational wear, or lower refurbishment feasibility."
    )

    st.divider()
    st.subheader("5. Recommended Recovery Pathway")
    st.markdown(
        "Provides an automatic recommendation for the future management of the "
        "recovered float. The pathway is determined through a simple decision "
        "rule based on the seven technical subsystem scores (excluding "
        "Documentation & Traceability) and the feasibility of refurbishment."
    )
    st.markdown(
        "- **Redeploy:** all seven technical subsystem scores are ≥3.\n"
        "- **Refurbish:** one or more technical subsystem scores are below 3, "
        "but refurbishment remains feasible.\n"
        "- **Retire:** refurbishment is not considered feasible."
    )
    st.markdown(
        "**Documentation & Traceability** is retained as a qualitative "
        "assessment only and does not affect the automatic pathway recommendation."
    )
    st.info(
        "This output is intended as a decision-support recommendation, rather "
        "than a substitute for expert technical assessment."
    )
    st.markdown(
        "**Refurbishment feasibility criteria:** refurbishment is considered "
        "feasible when the float cannot be directly redeployed but none of the "
        "critical refurbishment criteria indicates a critical constraint: "
        "manufacturer support must not be “None”, calibration must be available "
        "or limited, spare parts must be available or partially available, and "
        "repair feasibility must not be “Low”."
    )

    st.divider()
    st.subheader("6. Book Value (€)")
    st.markdown(
        "Book Value provides a transparent and traceable reference value for "
        "customs valuation where import duties or taxes are applicable. Returned "
        "Goods relief may apply where the relevant customs conditions are "
        "fulfilled. The Book Value is calculated using an exponential "
        "depreciation model, based on the original purchase price, residual "
        "value, estimated useful life and current age of the float. This provides "
        "institutions with a traceable and methodologically justified value to "
        "declare to customs authorities, rather than relying on an arbitrary "
        "estimation of the recovered float's value. The calculated Book Value "
        "therefore provides a documented basis for customs valuation, while its "
        "final acceptance remains subject to the applicable customs rules and "
        "the competent customs authority."
    )
    st.latex(
        r"V_t = V_0 \left(\frac{V_r}{V_0}\right)^{t/T}"
    )

    st.divider()
    st.subheader("7. Operational Use Assumption")
    st.markdown(
        "ARAT intentionally uses completed profiles as a simplified proxy for "
        "cumulative operational use. Although profiling depth influences the "
        "energy consumption and mechanical stress associated with each cycle, "
        "incorporating depth-dependent energy budgets would require a platform- "
        "and mission-specific model beyond the scope of the current "
        "technical-economic assessment."
    )

    st.divider()
    st.subheader("8. Customs & Import Assessment")
    st.markdown(
        "The ARAT v1.0 Assessment sheet defines the Applicable Tax Rate as an "
        "estimated effective tax rate applicable to the specific import case, "
        "based on the relevant national customs and tax rules. It is not a "
        "universal EU rate and may include applicable import duties and taxes."
    )
    st.markdown(
        "Estimated Import Charges are calculated from Book Value and the "
        "Applicable Tax Rate. This is an indicative estimate and may vary "
        "according to the applicable customs valuation, national rules and any "
        "exemptions or reliefs."
    )

elif page == "Parameters & Reference Data":
    st.header("Parameters & Reference Data")
    st.caption(
        "Reference values and partner-adjustable assumptions documented "
        "in the ARAT v1.0 workbook."
    )

    st.subheader("1. Residual Value at End of Estimated Useful Life")
    st.markdown(
        "Set the residual value as a percentage of the original purchase price. "
        "The selected percentage is used in the exponential Book Value "
        "depreciation formula according to the float mission type."
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.number_input(
            "Core residual value (%)",
            min_value=0.0,
            max_value=100.0,
            step=0.1,
            key="residual_core_pct"
        )
    with col2:
        st.number_input(
            "BGC residual value (%)",
            min_value=0.0,
            max_value=100.0,
            step=0.1,
            key="residual_bgc_pct"
        )
    with col3:
        st.number_input(
            "Deep residual value (%)",
            min_value=0.0,
            max_value=100.0,
            step=0.1,
            key="residual_deep_pct"
        )

    st.info(
        "Workbook defaults: Core = 1.0%, BGC = 1.5%, Deep = 2.0%. "
        "Each partner can modify these values to reflect its own valuation criteria."
    )

    st.divider()
    st.subheader("2. RFVI Subsystem Weights")
    st.caption(
        "Adjust the relative contribution of each technical subsystem to the RFVI. "
        "Documentation & Traceability remains qualitative and is not included."
    )
    st.warning(
        "Important: RFVI weights directly influence the technical assessment, "
        "Residual Technical Value and related outputs. Define and validate them "
        "with the float manufacturer or relevant technical experts. Modify them "
        "cautiously and document any changes."
    )

    weight_labels = [
        ("weight_hull", "Hull / Pressure Case"),
        ("weight_buoyancy", "Buoyancy System"),
        ("weight_hydraulics", "Hydraulics"),
        ("weight_battery", "Battery System"),
        ("weight_telemetry", "Telemetry & Electronics"),
        ("weight_ctd", "CTD Sensor"),
        ("weight_bgc", "BGC Sensors"),
    ]

    rff_groups = [
        ("Manufacturer Support", [
            ("rff_manufacturer_full", "Full"),
            ("rff_manufacturer_limited", "Limited"),
            ("rff_manufacturer_none", "None"),
        ]),
        ("Calibration Available", [
            ("rff_calibration_yes", "Yes"),
            ("rff_calibration_limited", "Limited"),
            ("rff_calibration_no", "No"),
        ]),
        ("Spare Parts", [
            ("rff_spares_yes", "Yes"),
            ("rff_spares_partial", "Partial"),
            ("rff_spares_no", "No"),
        ]),
        ("Repair Feasibility", [
            ("rff_repair_high", "High"),
            ("rff_repair_medium", "Medium"),
            ("rff_repair_low", "Low"),
        ]),
    ]

    # Initialise temporary form widgets from the last applied parameters.
    all_parameter_keys = [key for key, _ in weight_labels]
    all_parameter_keys += [key for _, group in rff_groups for key, _ in group]
    for key in all_parameter_keys:
        _prepare_parameter_widget(key)

    # Explicit submission commits the edited values to calculation state.
    with st.form("arat_parameter_settings_form"):
        st.markdown("**RFVI subsystem weights**")
        weight_columns = st.columns(2)
        for index, (key, label) in enumerate(weight_labels):
            with weight_columns[index % 2]:
                st.number_input(
                    f"{label} weight",
                    min_value=0.0,
                    max_value=1.0,
                    step=0.01,
                    format="%.2f",
                    key=f"_ui_{key}",
                    help="Relative weight used by the RFVI calculation."
                )

        st.markdown("**RFF scoring mappings**")
        for group_label, mappings in rff_groups:
            st.markdown(f"**{group_label}**")
            mapping_columns = st.columns(len(mappings))
            for column, (key, option_label) in zip(mapping_columns, mappings):
                with column:
                    st.number_input(
                        option_label,
                        min_value=0.0,
                        max_value=1.0,
                        step=0.05,
                        format="%.2f",
                        key=f"_ui_{key}",
                        help="Score used in the RFF calculation (0–1)."
                    )

        apply_parameters = st.form_submit_button(
            "Apply parameter changes",
            type="primary",
            use_container_width=True
        )

    if apply_parameters:
        for key in all_parameter_keys:
            st.session_state[key] = float(st.session_state[f"_ui_{key}"])
        st.session_state["arat_parameters_applied"] = True
        _refresh_saved_results_from_parameters()
        st.success(
            "Parameter changes applied. Assessment and Results now use the updated values."
        )
        st.rerun()

    current_weight_sum = sum(st.session_state[key] for key, _ in weight_labels)
    st.metric("Sum of applied RFVI weights", f"{current_weight_sum:.2f}")
    st.caption(
        "The RFVI calculation normalises the weighted score by the sum of the "
        "weights. Therefore, weights do not have to sum to exactly 1.00; their "
        "relative proportions determine their influence. The ARAT v1.0 defaults sum to 0.90. "
        "Only values submitted with Apply parameter changes are used in calculations."
    )

    st.divider()
    st.subheader("4. Expected Operational Capacity by Model")
    st.caption(
        "Reference capacities and evidence recorded in the Operational_Capacity_by_model sheet. "
        "Select the value matching the float model and configuration when entering "
        "Expected Operational Capacity in Assessment."
    )
    capacity_data = [
        ["Core – NKE ARVOR-L", "TS, 2000 m, average CTD acquisition", 190, "NKE – ARVOR-L", "Manufacturer specification", "https://nke-instrumentation.com/wp-content/uploads/2018/01/ARVOR-L_UK2.pdf"],
        ["Core – NKE ARVOR-L", "TS, 2000 m, in ECO Ifremer mode", 250, "NKE – ARVOR-L", "Manufacturer specification", "https://nke-instrumentation.com/wp-content/uploads/2018/01/ARVOR-L_UK2.pdf"],
        ["Core – NKE ARVOR-I", "TS, 2000 m", 300, "NKE – ARVOR-I", "Manufacturer specification", "https://nke-instrumentation.com/produit/arvor-i/?utm_source=chatgpt.com"],
        ["Core – NKE ARVOR DO-I", "TS + DO, 2000 m", 300, "NKE – ARVOR DO-I", "Manufacturer specification", "https://nke-instrumentation.com/produit/arvor-do-i/?utm_source=chatgpt.com"],
        ["Deep – NKE Deep-Arvor", "CTD, 4000 m", 150, "NKE – Deep-Arvor", "Manufacturer specification", "https://nke-instrumentation.com/produit/deep-arvor/?utm_source=chatgpt.com"],
        ["Deep – NKE Deep-Arvor", "CTD + DO, 4000 m, continuous pumping", 130, "AMS Journals", "Peer-reviewed technical study / energy-budget assessment", "https://journals.ametsoc.org/view/journals/atot/33/5/jtech-d-15-0214_1.xml?utm_source=chatgpt.com"],
        ["Deep – NKE Deep-Arvor", "Spot sampling, 4000 m", 200, "Frontiers", "Technical/energy specification", "https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2020.577446/full?utm_source=chatgpt.com"],
        ["BGC – NKE PROVOR CTS4", "Standard BGC, 6 core variables", 181, "Euro-Argo ERIC", "Ifremer/Euro-Argo configuration estimate", "https://euroargodev.github.io/techworkshop/assets/slides/03_Herve_Claustre.pdf?utm_source=chatgpt.com"],
        ["BGC – NKE PROVOR CTS4", "BBP + Chl-a, metric resolution", 207, "Euro-Argo ERIC", "Ifremer/Euro-Argo configuration estimate", "https://euroargodev.github.io/techworkshop/assets/slides/03_Herve_Claustre.pdf?utm_source=chatgpt.com"],
        ["BGC – NKE PROVOR CTS4", "Standard + UVP", 180, "Euro-Argo ERIC", "Ifremer/Euro-Argo configuration estimate", "https://euroargodev.github.io/techworkshop/assets/slides/03_Herve_Claustre.pdf?utm_source=chatgpt.com"],
        ["BGC – NKE PROVOR CTS4", "1 profile at 2000 m every 3 cycles; others at 1000 m", 213, "Euro-Argo ERIC", "Ifremer/Euro-Argo configuration estimate", "https://euroargodev.github.io/techworkshop/assets/slides/03_Herve_Claustre.pdf?utm_source=chatgpt.com"],
        ["BGC – NKE PROVOR CTS4", "BBP + Chl-a metric resolution, mixed-depth", 207, "Euro-Argo ERIC", "Ifremer/Euro-Argo configuration estimate", "https://euroargodev.github.io/techworkshop/assets/slides/03_Herve_Claustre.pdf?utm_source=chatgpt.com"],
        ["BGC – NKE PROVOR CTS4", "(+)UVP, mixed-depth configuration", 180, "Euro-Argo ERIC", "Ifremer/Euro-Argo configuration estimate", "https://euroargodev.github.io/techworkshop/assets/slides/03_Herve_Claustre.pdf?utm_source=chatgpt.com"],
        ["BGC – NKE PROVOR CTS4", "2000 m, specific energy-budget configuration", 327, "Frontiers", "Energy-budget estimate", "https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2019.00502/full?utm_source=chatgpt.com"],
        ["BGC – UW SOCCOM APEX", "2000 m, specific BGC configuration", 262, "Frontiers", "Energy-budget estimate", "https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2019.00502/full?utm_source=chatgpt.com"],
    ]
    # Render evidence descriptions as discreet clickable links.
    # This avoids exposing long URLs or displaying Markdown syntax in the table.
    table_rows = []
    for row in capacity_data:
        evidence_label = row[4]
        source_url = row[5]
        safe_label = (
            evidence_label.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )
        safe_url = source_url.replace("&", "&amp;").replace('"', "&quot;")
        evidence_link = (
            f'<a href="{safe_url}" target="_blank" '
            f'rel="noopener noreferrer" style="color: inherit; '
            f'text-decoration: underline; text-decoration-color: #888;">'
            f'{safe_label}</a>'
        )
        table_rows.append(
            f"<tr><td>{row[0]}</td><td>{row[1]}</td>"
            f"<td style='text-align:right'>{row[2]}</td>"
            f"<td>{evidence_link}</td></tr>"
        )

    table_html = (
        "<table style='width:100%; border-collapse:collapse;'>"
        "<thead><tr>"
        "<th style='text-align:left'>Mission / Platform</th>"
        "<th style='text-align:left'>Configuration / Depth</th>"
        "<th style='text-align:right'>Expected Profiles / Cycles</th>"
        "<th style='text-align:left'>Evidence Type</th>"
        "</tr></thead><tbody>"
        + "".join(table_rows)
        + "</tbody></table>"
    )
    st.markdown(table_html, unsafe_allow_html=True)
