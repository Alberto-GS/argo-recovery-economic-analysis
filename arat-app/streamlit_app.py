
    
  
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="ARAT | Argo Recovery Assessment Tool",
    page_icon="🌊",
    layout="wide"
)

# Main header
st.title("🌊 ARAT")
st.subheader("Argo Recovery Assessment Tool")

# Sidebar navigation
st.sidebar.title("ARAT Navigation")

page = st.sidebar.radio(
    "Go to",
    [
        "Assessment",
        "Results",
        "Methodology",
        "Parameters & Reference Data"
    ]
)

# ASSESSMENT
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
            "Current Replacement Cost (€)",
            min_value=0.0,
            step=100.0
        )
        purchase_price = st.number_input(
            "Purchase Price Back Then (€)",
            min_value=0.0,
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
            step=0.1
        )

    with col2:
        useful_life = st.number_input(
            "Estimated Useful Life (years)",
            min_value=0.1,
            step=0.1
        )

    with col3:
        operational_capacity = st.number_input(
            "Expected Operational Capacity (cycles)",
            min_value=1,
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
            step=100
        )

