import streamlit as st

# Page configuration
st.set_page_config(
    page_title="ARAT | Argo Recovery Assessment Tool",
    page_icon="🌊",
    layout="wide"
)

# Main title
st.title("🌊 ARAT")
st.subheader("Argo Recovery Assessment Tool")

st.markdown("---")

st.markdown(
    """
    ### Float Recovery Assessment

    ARAT is a decision-support tool designed to assess recovered
    Argo floats and support decisions on their future recovery pathway.

    Select **Assessment** in the sidebar to begin.
    """
)

# Sidebar
st.sidebar.title("ARAT Navigation")
st.sidebar.markdown("")

page = st.sidebar.radio(
    "Go to",
    [
        "Assessment",
        "Results",
        "Methodology",
        "Parameters & Reference Data"
    ]
)

if page == "Assessment":

    st.header("Float Identification")
    st.caption("Basic information about the recovered Argo float.")

    col1, col2 = st.columns(2)

    with col1:
        float_id = st.text_input("Float ID")
        recovery_date = st.date_input("Recovery Date")
        recovery_location = st.text_input("Recovery Location")
        technical_status = st.text_input("Current Technical Status")

        replacement_cost = st.number_input(
            "Current Replacement Cost (€)",
            min_value=0.0,
            step=100.0
        )

    with col2:
        purchase_price = st.number_input(
            "Purchase Price Back Then (€)",
            min_value=0.0,
            step=100.0
        )

        age = st.number_input(
            "Age (years)",
            min_value=0.0,
            step=0.1
        )

        useful_life = st.number_input(
            "Estimated Useful Life (years)",
            min_value=0.1,
            step=0.1
        )

        operational_capacity = st.number_input(
            "Expected Operational Capacity (cycles)",
            min_value=1,
            step=1
        )
elif page == "Results":
    st.header("Results")
elif page == "Methodology":
    st.header("Methodology")
elif page == "Parameters & Reference Data":
    st.header("Parameters & Reference Data")
