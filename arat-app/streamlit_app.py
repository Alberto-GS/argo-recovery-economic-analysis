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
    st.header("Assessment")
elif page == "Results":
    st.header("Results")
elif page == "Methodology":
    st.header("Methodology")
elif page == "Parameters & Reference Data":
    st.header("Parameters & Reference Data")
