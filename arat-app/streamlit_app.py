    score_options = [0, 1, 2, 3, 4, 5]
    score_labels = {
        0: "0 — Non-functional",
        1: "1 — Very poor",
        2: "2 — Poor",
        3: "3 — Fair",
        4: "4 — Good",
        5: "5 — Fully functional"
    }

    col1, col2 = st.columns(2)

    with col1:
        hull_score = st.selectbox(
            "Hull / Pressure Case",
            options=score_options,
            index=None,
            placeholder="Select score",
            format_func=lambda score: score_labels[score]
        )

        buoyancy_score = st.selectbox(
            "Buoyancy System",
            options=score_options,
            index=None,
            placeholder="Select score",
            format_func=lambda score: score_labels[score]
        )

        hydraulics_score = st.selectbox(
            "Hydraulics",
            options=score_options,
            index=None,
            placeholder="Select score",
            format_func=lambda score: score_labels[score]
        )

        battery_score = st.selectbox(
            "Battery System",
            options=score_options,
            index=None,
            placeholder="Select score",
            format_func=lambda score: score_labels[score]
        )

    with col2:
        telemetry_score = st.selectbox(
            "Telemetry & Electronics",
            options=score_options,
            index=None,
            placeholder="Select score",
            format_func=lambda score: score_labels[score]
        )

        ctd_score = st.selectbox(
            "CTD Sensor",
            options=score_options,
            index=None,
            placeholder="Select score",
            format_func=lambda score: score_labels[score]
        )

        bgc_score = st.selectbox(
            "BGC Sensors",
            options=score_options,
            index=None,
            placeholder="Select score",
            format_func=lambda score: score_labels[score]
        )

        documentation_score = st.selectbox(
            "Documentation & Traceability",
            options=score_options,
            index=None,
            placeholder="Select score",
            format_func=lambda score: score_labels[score]
        )

# ============================================================
# PLACEHOLDER PAGES
# ============================================================
elif page == "Results":
    st.header("Results")
    st.info("Results will be developed in a later step.")

elif page == "Methodology":
    st.header("Methodology")
    st.info("Methodology content will be added in a later step.")

elif page == "Parameters & Reference Data":
    st.header("Parameters & Reference Data")
    st.info("Reference parameters will be added in a later step.")

