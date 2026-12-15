import streamlit as st

st.set_page_config(
    page_title="ARAT | Argo Recovery Assessment Tool",
    page_icon="🌊",
    layout="wide"
)

st.title("🌊 ARAT")
st.subheader("Argo Recovery Assessment Tool")

st.sidebar.title("ARAT Navigation")
page = st.sidebar.radio(
    "Go to",
    ["Assessment", "Results", "Methodology", "Parameters & Reference Data"]
)

if page == "Assessment":
    # FLOAT IDENTIFICATION
    st.header("Float Identification")
    st.caption("Basic information about the recovered Argo float.")

    col1, col2 = st.columns(2)
    with col1:
        float_id = st.text_input("Float ID")
        recovery_date = st.date_input("Recovery Date")
        recovery_location = st.text_input("Recovery Location")
        technical_status = st.text_input("Current Technical Status")
    with col2:
        replacement_cost = st.number_input(
            "Current Replacement Cost (€)", min_value=0.0, step=100.0
        )
        purchase_price = st.number_input(
            "Purchase Price Back Then (€)", min_value=0.0, step=100.0
        )

    st.divider()

    # OPERATION INFORMATION
    st.header("Operation Information")
    st.caption("Operational lifetime and mission capacity.")

    col1, col2, col3 = st.columns(3)
    with col1:
        age = st.number_input("Age (years)", min_value=0.0, step=0.1)
    with col2:
        useful_life = st.number_input(
            "Estimated Useful Life (years)", min_value=0.1, step=0.1
        )
    with col3:
        operational_capacity = st.number_input(
            "Expected Operational Capacity (cycles)", min_value=1, step=1
        )

    st.divider()

    # OPERATIONAL HISTORY
    st.header("Operational History")
    st.caption("Operational record and mission characteristics.")

    col1, col2 = st.columns(2)
    with col1:
        maximum_profile_depth = st.number_input(
            "Maximum Profile Depth (m)", min_value=0, step=100
        )
        completed_cycles = st.number_input(
            "Completed Cycles", min_value=0, step=1
        )
        mission_type = st.text_input("Mission Type")
    with col2:
        maximum_depth = st.number_input(
            "Maximum Depth (m)", min_value=0, step=100
        )
        known_anomalies = st.text_area("Known Anomalies")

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
            "Hull / Pressure Case", score_options, index=None,
            placeholder="Select score", format_func=lambda x: score_labels[x]
        )
        buoyancy_score = st.selectbox(
            "Buoyancy System", score_options, index=None,
            placeholder="Select score", format_func=lambda x: score_labels[x]
        )
        hydraulics_score = st.selectbox(
            "Hydraulics", score_options, index=None,
            placeholder="Select score", format_func=lambda x: score_labels[x]
        )
        battery_score = st.selectbox(
            "Battery System", score_options, index=None,
            placeholder="Select score", format_func=lambda x: score_labels[x]
        )
    with col2:
        telemetry_score = st.selectbox(
            "Telemetry & Electronics", score_options, index=None,
            placeholder="Select score", format_func=lambda x: score_labels[x]
        )
        ctd_score = st.selectbox(
            "CTD Sensor", score_options, index=None,
            placeholder="Select score", format_func=lambda x: score_labels[x]
        )
        bgc_score = st.selectbox(
            "BGC Sensors", score_options, index=None,
            placeholder="Select score", format_func=lambda x: score_labels[x]
        )
        documentation_score = st.selectbox(
            "Documentation & Traceability", score_options, index=None,
            placeholder="Select score", format_func=lambda x: score_labels[x]
        )

    # RFVI CALCULATION
    st.divider()
    st.header("Residual Functional Value Index (RFVI)")

    subsystem_scores = [
        hull_score,
        buoyancy_score,
        hydraulics_score,
        battery_score,
        telemetry_score,
        ctd_score,
        bgc_score,
    ]

    # Weights copied from the Parameters sheet in ARAT_v1.0.
    subsystem_weights = [0.20, 0.10, 0.10, 0.10, 0.15, 0.15, 0.10]

    if all(score is not None for score in subsystem_scores):
        weighted_score = sum(
            score * weight
            for score, weight in zip(subsystem_scores, subsystem_weights)
        )
        rfvi = (weighted_score / sum(subsystem_weights)) / 5 * 100
        st.metric("RFVI", f"{rfvi:.2f}%")
        st.caption(
            "Calculated from the seven technical subsystems only. "
            "Documentation & Traceability is excluded."
        )
    else:
        st.info("Select a score for all seven technical subsystems to calculate the RFVI.")

    st.divider()

    # REFURBISHMENT ASSESSMENT
    st.header("Refurbishment Assessment")
    st.caption("Assess the availability and feasibility of restoring the float.")

    col1, col2 = st.columns(2)
    with col1:
        manufacturer_support = st.selectbox(
            "Manufacturer Support",
            ["Full", "Limited", "None"],
            index=None,
            placeholder="Select option"
        )
        calibration_available = st.selectbox(
            "Calibration Available",
            ["Yes", "Limited", "No"],
            index=None,
            placeholder="Select option"
        )
    with col2:
        spare_parts_available = st.selectbox(
            "Spare Parts Available",
            ["Yes", "Partial", "No"],
            index=None,
            placeholder="Select option"
        )
        repair_feasibility = st.selectbox(
            "Repair Feasibility",
            ["High", "Medium", "Low"],
            index=None,
            placeholder="Select option"
        )

elif page == "Results":
    st.header("Results")
    st.info("Results will be developed in a later step.")

elif page == "Methodology":
    st.header("Methodology")
    st.info("Methodology content will be added in a later step.")

elif page == "Parameters & Reference Data":
    st.header("Parameters & Reference Data")
    st.info("Reference parameters will be added in a later step.")
