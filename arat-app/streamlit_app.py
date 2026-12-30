from datetime import date
from io import BytesIO
import html
import streamlit as st
from st_rsuite import date_picker
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle



def _build_assessment_pdf(results):
    """Build a downloadable PDF report for the current ARAT v3.0 development assessment."""
    output = BytesIO()
    doc = SimpleDocTemplate(
        output, pagesize=A4, rightMargin=18*mm, leftMargin=18*mm,
        topMargin=17*mm, bottomMargin=17*mm
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ARATv2Title", parent=styles["Title"],
        textColor=colors.HexColor("#123047"), fontName="Helvetica-Bold",
        fontSize=19, leading=23, alignment=1, spaceAfter=5*mm
    ))
    styles.add(ParagraphStyle(
        name="ARATv2Section", parent=styles["Heading2"],
        textColor=colors.HexColor("#006F9D"), fontName="Helvetica-Bold",
        fontSize=12, leading=15, spaceBefore=4*mm, spaceAfter=2*mm
    ))
    styles.add(ParagraphStyle(
        name="ARATv2Small", parent=styles["BodyText"],
        fontSize=8, leading=11, textColor=colors.HexColor("#607789")
    ))
    styles.add(ParagraphStyle(
        name="ARATv2TableCell", parent=styles["BodyText"],
        fontName="Helvetica", fontSize=8, leading=10,
        textColor=colors.HexColor("#263746"), spaceAfter=0
    ))
    styles.add(ParagraphStyle(
        name="ARATv2TableHeader", parent=styles["ARATv2TableCell"],
        fontName="Helvetica-Bold", textColor=colors.white
    ))

    def eur(value):
        return f"€\u00a0{value:,.2f}"

    def cell(value, style="ARATv2TableCell"):
        text = str(value if value is not None else "Not available")
        return Paragraph(html.escape(text), styles[style])
    story = [
        Paragraph("Argo Recovery Assessment Tool (ARAT)", styles["ARATv2Title"]),
        Paragraph("Assessment report — ARAT v3.0 Development", styles["ARATv2Small"]),
        Spacer(1, 4*mm),
    ]

    def add_table(title, rows):
        story.append(Paragraph(title, styles["ARATv2Section"]))
        data = [[cell("Item", "ARATv2TableHeader"), cell("Assessment result", "ARATv2TableHeader")]] + [
            [cell(k), cell(v)] for k, v in rows
        ]
        table = Table(data, colWidths=[72*mm, 96*mm], repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#123047")),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
            ("FONTNAME", (0,1), (0,-1), "Helvetica-Bold"),
            ("FONTSIZE", (0,0), (-1,-1), 8),
            ("LEADING", (0,0), (-1,-1), 10),
            ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#D8E2E9")),
            ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#F5F8FA")]),
            ("VALIGN", (0,0), (-1,-1), "TOP"),
            ("LEFTPADDING", (0,0), (-1,-1), 6),
            ("RIGHTPADDING", (0,0), (-1,-1), 6),
            ("TOPPADDING", (0,0), (-1,-1), 5),
            ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ]))
        story.append(table)

    add_table("Float summary", [
        ("Float ID", results.get("float_id")),
        ("Configuration", results.get("mission_type")),
        ("Installed additional instruments", ", ".join(results.get("installed_sensors", [])) or "None"),
        ("Current replacement cost", eur(results.get("current_replacement_cost", 0))),
        ("Recovery date", results.get("recovery_date")),
        ("Recovery location", results.get("recovery_location")),
        ("Current technical status", results.get("technical_status")),
    ])
    add_table("Recovery Decision", [
        ("Operational History", f"Age: {results.get('operational_age', 0.0):.2f} years; completed cycles: {results.get('completed_cycles', '—')}; maximum operating depth: {results.get('maximum_profile_depth', '—')} dbar; known anomalies: {results.get('known_anomalies') or 'Not recorded'}"),
        ("Technical Information", results.get("known_technical_information") or "Not recorded"),
        ("Recovery Feasibility", results.get("recovery_feasibility", "Not assessed")),
        ("Preliminary Recovery Cost", (f"{results.get('total_transport_status', 'Incomplete')}: {eur(results.get('total_transport_cost', 0.0))}" if results.get("total_transport_status") != "Incomplete" else f"Incomplete — known / estimated subtotal: {eur(results.get('total_transport_cost', 0.0))}")),
        ("Potential Value", results.get("potential_value", "Not assessed")),
        ("Recovery Recommendation", "Decision rules not yet implemented"),
        ("Decision Rationale", "Not available until the recovery decision rules are defined and approved."),
    ])
    add_table("Economic assessment", [
        ("Residual Technical Value (RTV)", eur(results["residual_technical_value"])),
        ("Book Value", eur(results["book_value"])),
        ("Applicable Tax Rate", f"{results['applicable_tax_rate']:.2f}%"),
        ("Estimated Import Charges", eur(results["estimated_import_charges"])),
        ("Original Acquisition Cost (estimated proxy)" if results.get("purchase_price_is_estimated") else "Original Acquisition Cost", eur(results.get("purchase_price", 0))),
        ("Residual value assumption", f"{results.get('residual_value_rate', 0):.2f}%"),
    ])
    add_table("Technical assessment", [
        ("RFVI", f"{results['rfvi']:.2f}%"),
        ("RUF", f"{results['ruf']:.2f}%"),
        ("RFF", f"{results['rff']:.2f}%"),
        ("Recommended Recovery Pathway", results.get("recovery_pathway")),
    ])
    add_table("Subsystem condition and RFVI weights", [
        (name, f"Score: {results['subsystem_scores'].get(name, '—')} · Weight: {weight*100:.2f}%")
        for name, weight in results.get("rfvi_weights_used", {}).items()
    ])
    add_table("Refurbishment assessment", [
        ("Manufacturer Support", results.get("manufacturer_support")),
        ("Calibration Available", results.get("calibration_available")),
        ("Spare Parts Available", results.get("spare_parts_available")),
        ("Repair Feasibility", results.get("repair_feasibility")),
    ])
    add_table("Recovery & transport assessment", [
        ("Recovery location → Laboratory", (
            ("Unknown" if results.get("recovery_transport_status", "Unknown") == "Unknown"
             else "In-kind — no additional monetary cost" if results.get("recovery_transport_status") == "In-kind"
             else "Not applicable" if results.get("recovery_transport_status") == "Not applicable"
             else f"{results.get('recovery_transport_status')}: {eur(results.get('recovery_transport_cost', 0))}")
        )),
        ("Laboratory → Manufacturer", (
            "Not required" if results.get("manufacturer_shipment_required") == "No"
            else "Not yet determined" if results.get("manufacturer_shipment_required") == "Not yet determined"
            else f"{results.get('manufacturer_transport_status')}: " + (eur(results.get("manufacturer_transport_cost", 0)) if results.get("manufacturer_transport_cost") is not None else "no monetary amount recorded")
        )),
        ("Manufacturer → Laboratory", (
            "Not applicable" if results.get("return_shipment_authorised") in ("No", "Not applicable")
            else "Not yet determined" if results.get("return_shipment_authorised") == "Not yet determined"
            else f"{results.get('return_transport_status')}: " + (eur(results.get("return_transport_cost", 0)) if results.get("return_transport_cost") is not None else "unknown")
        )),
        ("Total Transport Cost", f"{results.get('total_transport_status', 'Incomplete')}: {eur(results.get('total_transport_cost', 0))}"),
    ])
    story.extend([
        Spacer(1, 4*mm),
        Paragraph(
            "This report summarises the information entered and indicators calculated "
            "during the current ARAT v3.0 development session. Assessment data are not permanently "
            "stored or centrally shared by ARAT. Transport costs are reported separately "
            "and are not included in the existing economic indicators.",
            styles["ARATv2Small"]
        )
    ])
    doc.build(story)
    output.seek(0)
    return output.getvalue()


st.set_page_config(page_title="ARAT v3.0 | Argo Recovery Assessment Tool", layout="wide")

st.markdown(
    """
    <style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

:root {
  --arat-navy:#123047; --arat-blue:#006F9D; --arat-yellow:#FEC91D;
  --arat-ink:#263746; --arat-muted:#607789; --arat-line:#D8E2E9;
  --arat-surface:#FFFFFF; --arat-canvas:#F5F8FA;
}
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
  color-scheme:light !important; background:var(--arat-canvas);
  color:var(--arat-ink);
}
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.block-container {max-width:1440px;padding:2rem 3rem 4rem;}
h1,h2,h3,h4 {font-family:'Manrope',sans-serif !important;color:var(--arat-blue) !important;letter-spacing:-.025em;}
h1 {font-weight:800 !important;font-size:2.15rem !important;}
h2 {font-weight:750 !important;font-size:1.55rem !important;}
/* Keep Streamlit subheaders visually consistent with ARAT block headings. */
[data-testid="stHeading"] h3,
[data-testid="stHeading"] h3 span,
.stHeading h3,
.stHeading h3 span,
[data-testid="stMarkdownContainer"] h3 {
  font-family:'Manrope',sans-serif !important;
  color:#006F9D !important;
  font-size:1.18rem !important;
  font-weight:700 !important;
  line-height:1.35 !important;
  letter-spacing:-.025em !important;
  margin-top:.35rem !important;
  margin-bottom:.55rem !important;
}
p,label,.stCaption {color:var(--arat-ink);}
[data-testid="stCaptionContainer"] p {color:var(--arat-muted);font-size:.88rem;}
[data-testid="stHeader"] {background:rgba(244,247,250,.92);}
[data-testid="stToolbar"] {right:1.5rem;}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#102A43 0%,#163B56 100%);border-right:1px solid rgba(255,255,255,.08);}
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] label,[data-testid="stSidebar"] p {color:#F0F6FA !important;}
[data-testid="stSidebar"] [data-testid="stRadio"] label {color:#D9E8F0 !important;padding:.35rem .45rem;border-radius:8px;}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {background:rgba(0,111,157,.34);color:#FFFFFF !important;font-weight:700;}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] {gap:.35rem;}
/* ARAT navigation radio: target the actual Streamlit radio indicator. */
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input[type="radio"]:checked) > div > div:first-child {
  background-color:#FEC91D !important;
  border-color:#FEC91D !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input[type="radio"]:checked) > div > div:first-child > div {
  background-color:#006F9D !important;
  border-color:#006F9D !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] input[type="radio"] {
  accent-color:#FEC91D !important;
}


/* Consistent light controls: target both Streamlit widgets and their actual BaseWeb/React-Aria surfaces. */
[data-testid="stMain"] [data-testid="stTextInput"],
[data-testid="stMain"] [data-testid="stNumberInput"],
[data-testid="stMain"] [data-testid="stDateInput"],
[data-testid="stMain"] [data-testid="stTextArea"],
[data-testid="stMain"] [data-testid="stSelectbox"],
[data-testid="stMain"] [data-testid="stMultiSelect"] {color-scheme:light !important;}

/* Streamlit text-input root wrapper: this is the outer element that was retaining the dark theme. */
[data-testid="stMain"] [data-testid="stTextInputRootElement"] {
  background:#FFFFFF !important;
  background-color:#FFFFFF !important;
  border:1px solid #C9DFE9 !important;
  border-radius:8px !important;
  box-shadow:none !important;
  outline:none !important;
  color-scheme:light !important;
}

/* Text, date and textarea input shells */
[data-testid="stMain"] [data-testid="stTextInput"] [data-baseweb="input"],
[data-testid="stMain"] [data-testid="stDateInput"] [data-baseweb="input"],
[data-testid="stMain"] [data-testid="stTextArea"] [data-baseweb="textarea"],
[data-testid="stMain"] [data-testid="stTextInput"] input,
[data-testid="stMain"] [data-testid="stDateInput"] input,
[data-testid="stMain"] [data-testid="stTextArea"] textarea {
  background:#FFFFFF !important;background-color:#FFFFFF !important;color:#263746 !important;
  border:1px solid #C9DFE9 !important;border-radius:8px !important;
  outline:none !important;box-shadow:none !important;color-scheme:light !important;
}
/* Text area: in this Streamlit build the visible dark outline belongs to
   the outer stTextAreaRootElement wrapper, not only to the textarea itself. */
[data-testid="stMain"] [data-testid="stTextAreaRootElement"] {
  background:#FFFFFF !important;
  background-color:#FFFFFF !important;
  border:1px solid #C9DFE9 !important;
  border-radius:8px !important;
  box-shadow:none !important;
  outline:none !important;
  color-scheme:light !important;
}
[data-testid="stMain"] [data-testid="stTextAreaRootElement"] textarea {
  background:transparent !important;
  background-color:transparent !important;
  color:#263746 !important;
  border:0 !important;
  border-radius:8px !important;
  outline:none !important;
  box-shadow:none !important;
  color-scheme:light !important;
}
[data-testid="stMain"] [data-testid="stTextAreaRootElement"] textarea::placeholder {
  color:#8798A5 !important;
  -webkit-text-fill-color:#8798A5 !important;
  opacity:1 !important;
}
[data-testid="stMain"] [data-testid="stTextAreaRootElement"]:focus-within {
  border-color:#006F9D !important;
  box-shadow:0 0 0 2px rgba(0,111,157,.12) !important;
}

/* Date input: the React-Aria field wrapper itself was retaining the dark background. */
[data-testid="stMain"] [data-testid="stDateInputField"] {
  background:#FFFFFF !important;
  background-color:#FFFFFF !important;
  color:#263746 !important;
  border:1px solid #C9DFE9 !important;
  border-radius:8px !important;
  box-shadow:none !important;
  color-scheme:light !important;
}
[data-testid="stMain"] [data-testid="stDateInputField"] *,
[data-testid="stMain"] [data-testid="stDateInputField"] [role="spinbutton"] {
  color:#263746 !important;
  /* Match the typography used by the standard Streamlit text inputs. */
  font-family:'Source Sans',sans-serif !important;
  font-size:0.875rem !important;
  font-weight:400 !important;
  line-height:1.4 !important;
  letter-spacing:normal !important;
  color-scheme:light !important;
}
[data-testid="stMain"] [data-testid="stDateInputField"]:focus-within {
  border-color:#006F9D !important;
  box-shadow:0 0 0 2px rgba(0,111,157,.12) !important;
}

/* Number input uses a different wrapper in recent Streamlit releases. */
[data-testid="stMain"] [data-testid="stNumberInput"] [data-baseweb="input"],
[data-testid="stMain"] [data-testid="stNumberInput"] [data-testid="stNumberInputContainer"],
[data-testid="stMain"] [data-testid="stNumberInput"] [data-testid="stNumberInputField"] {
  background:#FFFFFF !important;background-color:#FFFFFF !important;color:#263746 !important;
  border:1px solid #C9DFE9 !important;border-radius:8px !important;
  outline:none !important;box-shadow:none !important;color-scheme:light !important;
}
[data-testid="stMain"] [data-testid="stNumberInput"] input {
  background:transparent !important;color:#263746 !important;border:0 !important;
  outline:0 !important;box-shadow:none !important;color-scheme:light !important;
}
/* Selectboxes in the current Streamlit build use React-Aria, not BaseWeb.
   Style the complete control, including its separate dropdown-trigger button. */
[data-testid="stMain"] [data-testid="stSelectbox"] .react-aria-ComboBox [role="group"] {
  display:flex !important;
  align-items:stretch !important;
  background:#FFFFFF !important;
  background-color:#FFFFFF !important;
  border:1px solid #C9DFE9 !important;
  border-radius:8px !important;
  overflow:hidden !important;
  box-shadow:none !important;
  color-scheme:light !important;
}
[data-testid="stMain"] [data-testid="stSelectbox"] .react-aria-ComboBox input[role="combobox"] {
  background:#FFFFFF !important;
  background-color:#FFFFFF !important;
  color:#263746 !important;
  border:0 !important;
  border-radius:8px 0 0 8px !important;
  outline:none !important;
  box-shadow:none !important;
  color-scheme:light !important;
}
[data-testid="stMain"] [data-testid="stSelectbox"] .react-aria-ComboBox button {
  background:#EAF4F8 !important;
  background-color:#EAF4F8 !important;
  color:#006F9D !important;
  border:0 !important;
  border-left:1px solid #C9DFE9 !important;
  border-radius:0 7px 7px 0 !important;
  box-shadow:none !important;
  opacity:1 !important;
}
[data-testid="stMain"] [data-testid="stSelectbox"] .react-aria-ComboBox button:hover {
  background:#DCECF3 !important;
  color:#004F73 !important;
}
[data-testid="stMain"] [data-testid="stSelectbox"] .react-aria-ComboBox button svg {
  fill:none !important;
  stroke:currentColor !important;
}
[data-testid="stMain"] [data-testid="stSelectbox"] .react-aria-ComboBox [role="group"]:focus-within {
  border-color:#006F9D !important;
  box-shadow:0 0 0 2px rgba(0,111,157,.12) !important;
}

/* Retain compatibility with BaseWeb-based multiselect controls. */
[data-testid="stMain"] [data-testid="stMultiSelect"] [data-baseweb="select"],
[data-testid="stMain"] [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
[data-testid="stMain"] [data-testid="stMultiSelect"] [role="combobox"] {
  background:#FFFFFF !important;
  background-color:#FFFFFF !important;
  color:#263746 !important;
  border:1px solid #C9DFE9 !important;
  border-radius:8px !important;
  outline:none !important;
  box-shadow:none !important;
  color-scheme:light !important;
}
[data-testid="stMain"] [data-testid="stMultiSelect"] [data-baseweb="select"] * {
  color:#263746 !important;
  color-scheme:light !important;
}

/* Current Streamlit multiselect uses React-Aria. Style its actual outer
   group (rather than only the legacy BaseWeb elements) to prevent the
   dark default surface and restore a readable placeholder. */
[data-testid="stMain"] [data-testid="stMultiSelect"] .react-aria-ComboBox [role="group"] {
  display:flex !important;
  align-items:center !important;
  background:#FFFFFF !important;
  background-color:#FFFFFF !important;
  border:1px solid #C9DFE9 !important;
  border-radius:8px !important;
  min-height:2.5rem !important;
  box-shadow:none !important;
  outline:none !important;
  color-scheme:light !important;
}
[data-testid="stMain"] [data-testid="stMultiSelect"] .react-aria-ComboBox input[role="combobox"] {
  background:transparent !important;
  background-color:transparent !important;
  color:#263746 !important;
  -webkit-text-fill-color:#263746 !important;
  border:0 !important;
  outline:none !important;
  box-shadow:none !important;
  color-scheme:light !important;
  opacity:1 !important;
}
[data-testid="stMain"] [data-testid="stMultiSelect"] .react-aria-ComboBox input[role="combobox"]::placeholder {
  color:#607789 !important;
  -webkit-text-fill-color:#607789 !important;
  opacity:1 !important;
}
[data-testid="stMain"] [data-testid="stMultiSelect"] .react-aria-ComboBox button {
  background:#EAF4F8 !important;
  background-color:#EAF4F8 !important;
  color:#006F9D !important;
  border:0 !important;
  border-left:1px solid #C9DFE9 !important;
  border-radius:0 7px 7px 0 !important;
  box-shadow:none !important;
  opacity:1 !important;
}
[data-testid="stMain"] [data-testid="stMultiSelect"] .react-aria-ComboBox button:hover {
  background:#DCECF3 !important;
  color:#004F73 !important;
}
[data-testid="stMain"] [data-testid="stMultiSelect"] .react-aria-ComboBox button svg {
  fill:none !important;
  stroke:currentColor !important;
}
[data-testid="stMain"] [data-testid="stMultiSelect"] .react-aria-ComboBox [role="group"]:focus-within {
  border-color:#006F9D !important;
  box-shadow:0 0 0 2px rgba(0,111,157,.12) !important;
}
/* React-Aria selected tags: the current DOM exposes data-tag on the span,
   rather than the older stMultiSelectTag test id. Override the red default. */
[data-testid="stMain"] [data-testid="stMultiSelect"] [data-tag],
[data-testid="stMain"] [data-testid="stMultiSelect"] [data-tag] > span {
  background:#EAF4F8 !important;
  background-color:#EAF4F8 !important;
  color:#123047 !important;
  -webkit-text-fill-color:#123047 !important;
  border:1px solid #C9DFE9 !important;
  border-radius:6px !important;
  box-shadow:none !important;
}
[data-testid="stMain"] [data-testid="stMultiSelect"] [data-tag] button {
  background:transparent !important;
  color:#006F9D !important;
  border:0 !important;
  box-shadow:none !important;
}
[data-testid="stMain"] [data-testid="stMultiSelect"] [data-tag] button svg {
  fill:none !important;
  stroke:#006F9D !important;
}
/* React-Aria options popup, when opened. Streamlit versions differ in the
   portal wrapper, so target the listbox itself as well as known containers. */
#stPopover [role="listbox"],
[data-testid="stPopover"] [role="listbox"],
[role="listbox"] {
  background:#FFFFFF !important;
  background-color:#FFFFFF !important;
  color:#263746 !important;
  color-scheme:light !important;
}
#stPopover [role="option"],
[data-testid="stPopover"] [role="option"],
[role="listbox"] [role="option"] {
  background:#FFFFFF !important;
  color:#263746 !important;
  -webkit-text-fill-color:#263746 !important;
}
#stPopover [role="option"][aria-selected="true"],
[data-testid="stPopover"] [role="option"][aria-selected="true"],
[role="listbox"] [role="option"][aria-selected="true"] {
  background:#EAF4F8 !important;
  color:#123047 !important;
}
[role="listbox"] [role="option"]:hover {
  background:#F2F7FA !important;
}
[data-testid="stMain"] [data-testid="stTextInput"] [data-baseweb="input"]:focus-within,
[data-testid="stMain"] [data-testid="stDateInput"] [data-baseweb="input"]:focus-within,
[data-testid="stMain"] [data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within,
[data-testid="stMain"] [data-testid="stNumberInput"] [data-testid="stNumberInputContainer"]:focus-within,
[data-testid="stMain"] [data-testid="stSelectbox"] .react-aria-ComboBox [role="group"]:focus-within,
[data-testid="stMain"] [data-testid="stMultiSelect"] [role="combobox"]:focus-within {
  border-color:#006F9D !important;outline:none !important;box-shadow:0 0 0 2px rgba(0,111,157,.12) !important;
}
[data-testid="stMain"] [data-testid="stWidgetLabel"] *,
[data-testid="stMain"] [data-testid="stWidgetLabel"] p {
  color:#334E68 !important;opacity:1 !important;font-weight:700 !important;
}
[data-testid="stMain"] [data-testid="stNumberInput"] button,
[data-testid="stMain"] [data-testid="stDateInput"] button {
  background:#EAF4F8 !important;background-color:#EAF4F8 !important;color:#006F9D !important;
  border:1px solid #C9DFE9 !important;box-shadow:none !important;opacity:1 !important;
}
[data-testid="stMain"] [data-testid="stNumberInput"] button:hover,
[data-testid="stMain"] [data-testid="stDateInput"] button:hover {
  background:#DCECF3 !important;color:#004F73 !important;border-color:#006F9D !important;
}

/* Keep disabled number-input stepper controls visible.
   At the configured maximum, Streamlit disables the "+" button and
   applies its own faded styling. Preserve the disabled behaviour while
   keeping the plus/minus icon legible in the ARAT palette. */
[data-testid="stMain"] [data-testid="stNumberInput"] button:disabled,
[data-testid="stMain"] [data-testid="stNumberInput"] button[aria-disabled="true"] {
  background:#EAF4F8 !important;
  background-color:#EAF4F8 !important;
  color:#006F9D !important;
  -webkit-text-fill-color:#006F9D !important;
  border-color:#C9DFE9 !important;
  opacity:1 !important;
  cursor:not-allowed !important;
}
[data-testid="stMain"] [data-testid="stNumberInput"] button:disabled *,
[data-testid="stMain"] [data-testid="stNumberInput"] button[aria-disabled="true"] * {
  color:#006F9D !important;
  -webkit-text-fill-color:#006F9D !important;
  fill:#006F9D !important;
  stroke:#006F9D !important;
  opacity:1 !important;
}

/* ============================================================
   RECOVERY DATE — typography and React-Aria calendar palette
   Streamlit renders this calendar in #stFloatingOverlayPortal.
   The popup uses role="application", and the selected day uses
   data-selected="true" (not the older BaseWeb selectors).
   ============================================================ */

/* Keep every date segment visually consistent with the other inputs. */
[data-testid="stMain"] [data-testid="stDateInputField"],
[data-testid="stMain"] [data-testid="stDateInputField"] *,
[data-testid="stMain"] [data-testid="stDateInputField"] [role="spinbutton"],
[data-testid="stMain"] [data-testid="stDateInputField"] [contenteditable="true"] {
  /* Use the same font family, size and line height as the other input fields. */
  font-family:'Source Sans',sans-serif !important;
  font-size:0.875rem !important;
  font-weight:400 !important;
  line-height:1.4 !important;
  letter-spacing:normal !important;
}

/* Calendar popup: target the exact calendar root identified in Firefox.
   Streamlit gives this element data-testid="stDateInputCalendar". */
#stFloatingOverlayPortal [data-testid="stDateInputCalendar"] {
  background:#123047 !important;
  background-color:#123047 !important;
  color:#FFFFFF !important;
  border:1px solid #D8E2E9 !important;
  border-radius:10px !important;
  box-shadow:0 8px 24px rgba(16,42,67,.22) !important;
  color-scheme:dark !important;
  font-family:'DM Sans',sans-serif !important;
}

/* The date segment currently focused in the input was retaining Streamlit red. */
[data-testid="stMain"] [data-testid="stDateInputField"] [data-focused="true"] {
  background:#FEC91D !important;
  background-color:#FEC91D !important;
  color:#123047 !important;
  border-radius:5px !important;
}

/* Apply ARAT typography and readable text to the whole calendar. */
#stFloatingOverlayPortal [role="application"] *,
#stFloatingOverlayPortal [role="application"] *::before,
#stFloatingOverlayPortal [role="application"] *::after {
  font-family:'DM Sans',sans-serif !important;
  color-scheme:dark !important;
}

/* Month/year headings, weekday names and ordinary date numbers. */
#stFloatingOverlayPortal [role="application"] [role="heading"],
#stFloatingOverlayPortal [role="application"] [role="columnheader"],
#stFloatingOverlayPortal [role="application"] th,
#stFloatingOverlayPortal [role="application"] [role="gridcell"] {
  color:#FFFFFF !important;
}

/* Month/year navigation and day controls. */
#stFloatingOverlayPortal [role="application"] button,
#stFloatingOverlayPortal [role="application"] [role="button"] {
  background:transparent !important;
  color:#FFFFFF !important;
  border-color:transparent !important;
  box-shadow:none !important;
  font-family:'DM Sans',sans-serif !important;
}

#stFloatingOverlayPortal [role="application"] button:hover,
#stFloatingOverlayPortal [role="application"] [role="button"]:hover {
  background:#006F9D !important;
  color:#FFFFFF !important;
}

/* Selected date: ARAT yellow with navy text, replacing Streamlit red. */
#stFloatingOverlayPortal [role="application"] [data-selected="true"],
#stFloatingOverlayPortal [role="application"] [aria-selected="true"] {
  background:#FEC91D !important;
  background-color:#FEC91D !important;
  color:#123047 !important;
  border:1px solid #FEC91D !important;
  border-radius:8px !important;
  font-weight:700 !important;
}

/* React-Aria marks the focused day/segment with data-focused.
   Override the built-in red focus highlight with ARAT yellow. */
#stFloatingOverlayPortal [data-testid="stDateInputCalendar"] [data-focused="true"] {
  background:#FEC91D !important;
  background-color:#FEC91D !important;
  color:#123047 !important;
  border-color:#FEC91D !important;
}

/* Dates outside the current month remain subdued but readable. */
#stFloatingOverlayPortal [role="application"] [data-outside-month="true"] {
  color:#9FB4C2 !important;
}


/* Buttons — ARAT palette. Form submit buttons use the
   primaryFormSubmit kind in the current Streamlit build. */
.stButton > button,
.stFormSubmitButton > button,
[data-testid="stBaseButton-primaryFormSubmit"] {
  border-radius:9px;
  min-height:2.65rem;
  font-weight:700;
  border:1px solid var(--arat-blue);
  transition:all .15s ease-in-out;
}

/* Primary actions: ARAT yellow with dark navy text.
   Include Streamlit's current stBaseButton-primary test id: the older
   selectors alone do not catch every primary button in recent builds. */
.stButton button[kind="primary"],
.stFormSubmitButton button[kind="primary"],
button[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primaryFormSubmit"],
[data-testid="stFormSubmitButton"] button {
  background:#FEC91D !important;
  background-color:#FEC91D !important;
  color:#123047 !important;
  -webkit-text-fill-color:#123047 !important;
  border:1px solid #FEC91D !important;
  border-color:#FEC91D !important;
  box-shadow:none !important;
}

/* Ensure the button label and any nested icon use navy too. */
.stButton button[kind="primary"] *,
.stFormSubmitButton button[kind="primary"] *,
button[data-testid="stBaseButton-primary"] *,
[data-testid="stBaseButton-primary"] *,
[data-testid="stBaseButton-primaryFormSubmit"] *,
[data-testid="stFormSubmitButton"] button * {
  color:#123047 !important;
  -webkit-text-fill-color:#123047 !important;
  fill:#123047 !important;
}

/* Hover: slightly deeper yellow, preserving navy contrast. */
.stButton button[kind="primary"]:hover,
.stFormSubmitButton button[kind="primary"]:hover,
button[data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-primaryFormSubmit"]:hover,
[data-testid="stFormSubmitButton"] button:hover {
  background:#E6B400 !important;
  background-color:#E6B400 !important;
  color:#123047 !important;
  -webkit-text-fill-color:#123047 !important;
  border-color:#D6A500 !important;
}

/* Secondary buttons: white surface, navy text and ARAT blue outline. */
.stButton button[kind="secondary"],
.stFormSubmitButton button[kind="secondary"],
button[data-testid="stBaseButton-secondary"] {
  background:#FFFFFF !important;
  background-color:#FFFFFF !important;
  color:#123047 !important;
  -webkit-text-fill-color:#123047 !important;
  border:1px solid #006F9D !important;
  box-shadow:none !important;
}
.stButton button[kind="secondary"] *,
.stFormSubmitButton button[kind="secondary"] *,
button[data-testid="stBaseButton-secondary"] * {
  color:#123047 !important;
  -webkit-text-fill-color:#123047 !important;
  fill:#123047 !important;
}
.stButton button[kind="secondary"]:hover,
.stFormSubmitButton button[kind="secondary"]:hover,
button[data-testid="stBaseButton-secondary"]:hover {
  background:#EAF4F8 !important;
  background-color:#EAF4F8 !important;
  border-color:#006F9D !important;
}


/* RFVI details expander: keep the disclosure panel in ARAT's light visual language. */
[data-testid="stExpander"] {
  background:#FFFFFF !important;
  border:1px solid #D8E2E9 !important;
  border-radius:10px !important;
  box-shadow:none !important;
  overflow:hidden !important;
}
[data-testid="stExpander"] details,
[data-testid="stExpander"] details > summary,
[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
  background:#FFFFFF !important;
  color:#123047 !important;
}
[data-testid="stExpander"] details > summary {
  padding:13px 17px !important;
  font-weight:700 !important;
}
[data-testid="stExpander"] details > summary:hover {
  background:#EAF4F8 !important;
  color:#123047 !important;
}
[data-testid="stExpander"] details > summary p,
[data-testid="stExpander"] details > summary span,
[data-testid="stExpander"] details > summary svg {
  color:#123047 !important;
  fill:#123047 !important;
}
[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
  border-top:1px solid #E3EBF0 !important;
  padding:12px 16px 16px 16px !important;
}
/* Light RFVI table used inside the expander. */
/* Explicitly neutralise Streamlit/browser table borders, including dark-theme defaults. */
[data-testid="stExpander"] {
  border:1px solid #D8E2E9 !important;
  outline:0 !important;
  box-shadow:none !important;
}
[data-testid="stExpander"] details,
[data-testid="stExpander"] details > summary,
[data-testid="stExpander"] [data-testid="stExpanderDetails"],
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] {
  border-color:#E3EBF0 !important;
  outline:0 !important;
  box-shadow:none !important;
}
.arat-rfvi-details-table,
[data-testid="stExpander"] .arat-rfvi-details-table {
  width:100% !important;
  border:0 !important;
  outline:0 !important;
  border-collapse:collapse !important;
  border-spacing:0 !important;
  background:#FFFFFF !important;
  color:#263746 !important;
  font-size:.94rem !important;
  box-shadow:none !important;
}
.arat-rfvi-details-table thead,
.arat-rfvi-details-table tbody,
.arat-rfvi-details-table tr {
  border:0 !important;
  outline:0 !important;
  box-shadow:none !important;
}
.arat-rfvi-details-table th {
  background:#EAF1F6 !important;
  color:#123047 !important;
  font-weight:700 !important;
  text-align:left !important;
  padding:11px 13px !important;
  border:0 !important;
  border-bottom:1px solid #D8E2E9 !important;
  box-shadow:none !important;
}
.arat-rfvi-details-table td {
  background:#FFFFFF !important;
  color:#263746 !important;
  padding:10px 13px !important;
  border:0 !important;
  border-bottom:1px solid #E8EEF3 !important;
  box-shadow:none !important;
}
.arat-rfvi-details-table tr:nth-child(even) td {
  background:#F7F9FB !important;
}
.arat-rfvi-details-table tr:last-child td {
  border-bottom:0 !important;
}

/* Stage 1 results reuse the established light ARAT table treatment. */
.arat-stage1-table { margin:0 0 4px 0 !important; }
.arat-stage1-table th:first-child,
.arat-stage1-table td:first-child { width:29% !important; }
.arat-stage1-note {
  background:#EAF4F8 !important;
  border:1px solid #C9DFE9 !important;
  border-left:5px solid #006F9D !important;
  border-radius:9px !important;
  padding:14px 18px !important;
  color:#263746 !important;
  margin:8px 0 14px 0 !important;
  line-height:1.55 !important;
}

/* Metrics, alerts and tables */
[data-testid="stMetric"] {background:#FFFFFF;border:1px solid var(--arat-line);border-radius:12px;padding:1rem 1.1rem;box-shadow:0 2px 8px rgba(16,42,67,.035);}
[data-testid="stMetricLabel"] p {color:var(--arat-muted) !important;font-weight:600;font-size:.82rem;}
[data-testid="stMetricValue"] {color:var(--arat-navy);font-family:'Manrope',sans-serif;font-weight:800;}
[data-testid="stAlert"] {border-radius:11px !important;border:1px solid #C9DFE9 !important;border-left:5px solid #006F9D !important;background:#EAF4F8 !important;color:#263746 !important;box-shadow:none !important;}
[data-testid="stAlert"] * {color:#263746 !important;opacity:1 !important;}
[data-testid="stMarkdownContainer"] table {border-collapse:separate;border-spacing:0;overflow:hidden;border:1px solid var(--arat-line);border-radius:10px;background:#FFFFFF;}
[data-testid="stMarkdownContainer"] th {background:#EAF1F6;color:var(--arat-navy);font-weight:700;}
[data-testid="stMarkdownContainer"] td,[data-testid="stMarkdownContainer"] th {padding:.72rem .8rem;border-bottom:1px solid #E8EEF3;}
/* RFVI results table: explicitly remove browser/theme outer and vertical borders. */
[data-testid="stMarkdownContainer"] table.arat-rfvi-table,
[data-testid="stMarkdownContainer"] table.arat-rfvi-table thead,
[data-testid="stMarkdownContainer"] table.arat-rfvi-table tbody {
  border:0 !important; outline:0 !important; box-shadow:none !important;
}
[data-testid="stMarkdownContainer"] table.arat-rfvi-table th,
[data-testid="stMarkdownContainer"] table.arat-rfvi-table td {
  border-left:0 !important; border-right:0 !important; border-top:0 !important;
  border-bottom:1px solid #E3EBF0 !important;
}
[data-testid="stMarkdownContainer"] table.arat-rfvi-table tr:last-child td {
  border-bottom:0 !important;
}
.arat-rfvi-table-wrap {border:0 !important; outline:0 !important; box-shadow:none !important;}
/* Remove the remaining top rule above the RFVI table header. */
[data-testid="stMarkdownContainer"] .arat-rfvi-table-wrap table.arat-rfvi-table,
[data-testid="stMarkdownContainer"] .arat-rfvi-table-wrap table.arat-rfvi-table thead,
[data-testid="stMarkdownContainer"] .arat-rfvi-table-wrap table.arat-rfvi-table thead tr,
[data-testid="stMarkdownContainer"] .arat-rfvi-table-wrap table.arat-rfvi-table thead th,
[data-testid="stMarkdownContainer"] .arat-rfvi-table-wrap table.arat-rfvi-table tbody,
[data-testid="stMarkdownContainer"] .arat-rfvi-table-wrap table.arat-rfvi-table tbody tr:first-child td {
  border-top: 0 !important;
  outline: 0 !important;
  box-shadow: none !important;
}
[data-testid="stMarkdownContainer"] .arat-rfvi-table-wrap table.arat-rfvi-table {
  border: 0 !important;
  border-top: 0 !important;
  border-bottom: 0 !important;
}


hr {border-color:var(--arat-line);margin-top:1.5rem;margin-bottom:1.5rem;}
[data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] {scroll-margin-top:1rem;}

/* Exact Streamlit sidebar header collapse control (confirmed in browser inspector). */
[data-testid="stSidebarCollapseButton"] > button,
[data-testid="stSidebarCollapseButton"] > button[kind="headerNoPadding"] {
  display:flex !important;
  align-items:center !important;
  justify-content:center !important;
  background:#123047 !important;
  background-color:#123047 !important;
  color:#FEC91D !important;
  -webkit-text-fill-color:#FEC91D !important;
  border:1px solid #006F9D !important;
  border-radius:8px !important;
  opacity:1 !important;
  visibility:visible !important;
}
[data-testid="stSidebarCollapseButton"] > button svg,
[data-testid="stSidebarCollapseButton"] > button svg * {
  color:#FEC91D !important;
  fill:#FEC91D !important;
  stroke:#FEC91D !important;
  opacity:1 !important;
}

/* Exact collapsed-state control (confirmed in browser inspector).
   Streamlit renders this as stExpandSidebarButton with a Material Symbols span. */
[data-testid="stExpandSidebarButton"] {
  display:inline-flex !important;
  align-items:center !important;
  justify-content:center !important;
  background:#123047 !important;
  background-color:#123047 !important;
  color:#FEC91D !important;
  border:1px solid #006F9D !important;
  border-radius:8px !important;
  opacity:1 !important;
  visibility:visible !important;
  box-shadow:0 2px 6px rgba(16,42,67,.18) !important;
}
[data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"],
[data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"] * {
  color:#FEC91D !important;
  -webkit-text-fill-color:#FEC91D !important;
  fill:#FEC91D !important;
  opacity:1 !important;
}
[data-testid="stExpandSidebarButton"] span {
  color:#FEC91D !important;
  -webkit-text-fill-color:#FEC91D !important;
}

/* Footer */
.arat-brand-accent {height:4px;width:76px;background:#FEC91D;border-radius:4px;margin:.25rem 0 1.1rem;}
.arat-footer {display:flex;align-items:center;justify-content:space-between;gap:2rem;border-top:1px solid #D8E2E9;padding:1.4rem 0 .5rem;margin-top:3rem;background:#FFFFFF;}
.arat-sidebar-project-logo {display:flex;justify-content:center;align-items:center;margin:2.6rem auto 1.2rem;padding:0 .8rem;width:100%;}\n.arat-sidebar-project-logo img {display:block;width:118px;max-width:62%;height:auto;object-fit:contain;opacity:.98;}

.arat-footer-project {width:150px;max-width:22%;height:auto;object-fit:contain;flex:0 0 auto;}
.arat-footer-eu {width:min(820px,76%);height:auto;object-fit:contain;flex:1 1 auto;}
@media (max-width:700px) {.arat-footer{flex-direction:column;align-items:flex-start;gap:1rem}.arat-footer-project{max-width:180px;width:34%}.arat-footer-eu{width:100%}}
@media (max-width:900px) {.block-container{padding-left:1.2rem;padding-right:1.2rem}h1{font-size:1.8rem !important}}
/* Mobile navigation: keep Streamlit's collapsed-sidebar control visible. */
[data-testid="stSidebarCollapsedControl"],
[data-testid="stSidebarCollapsedControl"] button,
[data-testid="stHeader"] button[aria-label="Open sidebar"],
[data-testid="stHeader"] button[aria-label="Close sidebar"] {
  opacity:1 !important;
  visibility:visible !important;
}
[data-testid="stSidebarCollapsedControl"] button,
[data-testid="stHeader"] button[aria-label="Open sidebar"],
[data-testid="stHeader"] button[aria-label="Close sidebar"] {
  display:flex !important;
  align-items:center !important;
  justify-content:center !important;
  min-width:2.5rem !important;
  min-height:2.5rem !important;
  background:#123047 !important;
  color:#FEC91D !important;
  border:1px solid #006F9D !important;
  border-radius:8px !important;
  box-shadow:0 2px 6px rgba(16,42,67,.18) !important;
  z-index:1000010 !important;
}
[data-testid="stSidebarCollapsedControl"] button svg,
[data-testid="stHeader"] button[aria-label="Open sidebar"] svg,
[data-testid="stHeader"] button[aria-label="Close sidebar"] svg,
[data-testid="stSidebarCollapsedControl"] button svg *,
[data-testid="stHeader"] button[aria-label="Open sidebar"] svg *,
[data-testid="stHeader"] button[aria-label="Close sidebar"] svg * {
  color:#FEC91D !important;
  fill:#FEC91D !important;
  stroke:#FEC91D !important;
  opacity:1 !important;
}
/* Some Streamlit versions render the menu glyph as a nested icon/font element
   rather than a simple SVG. Force every part of the navigation icon to yellow. */
[data-testid="stSidebarCollapsedControl"] button *,
[data-testid="stHeader"] button[aria-label="Open sidebar"] *,
[data-testid="stHeader"] button[aria-label="Close sidebar"] * {
  color:#FEC91D !important;
  -webkit-text-fill-color:#FEC91D !important;
  opacity:1 !important;
}
[data-testid="stSidebarCollapsedControl"] button svg path,
[data-testid="stSidebarCollapsedControl"] button svg line,
[data-testid="stSidebarCollapsedControl"] button svg polyline,
[data-testid="stSidebarCollapsedControl"] button svg rect,
[data-testid="stHeader"] button[aria-label="Open sidebar"] svg path,
[data-testid="stHeader"] button[aria-label="Open sidebar"] svg line,
[data-testid="stHeader"] button[aria-label="Open sidebar"] svg polyline,
[data-testid="stHeader"] button[aria-label="Open sidebar"] svg rect,
[data-testid="stHeader"] button[aria-label="Close sidebar"] svg path,
[data-testid="stHeader"] button[aria-label="Close sidebar"] svg line,
[data-testid="stHeader"] button[aria-label="Close sidebar"] svg polyline,
[data-testid="stHeader"] button[aria-label="Close sidebar"] svg rect {
  stroke:#FEC91D !important;
  fill:#FEC91D !important;
}
@media (max-width: 768px) {
  [data-testid="stSidebarCollapsedControl"] {
    display:block !important;
    visibility:visible !important;
    opacity:1 !important;
    z-index:1000010 !important;
  }
  [data-testid="stHeader"] {
    min-height:3.25rem !important;
  }
}
/* Custom ARAT help tooltip: light background, readable text, no default black popover. */
.arat-field-label {
  display:flex;
  align-items:center;
  gap:7px;
  color:#35536A;
  font-weight:700;
  font-size:16px;
  margin:0 0 7px 0;
}
.arat-help {
  position:relative;
  display:inline-flex;
  align-items:center;
  justify-content:center;
  width:16px;
  height:16px;
  border:1px solid #6F9DB5;
  border-radius:50%;
  color:#39718F;
  background:#F3F8FA;
  font-size:11px;
  font-weight:700;
  line-height:1;
  cursor:help;
}
.arat-help::after {
  content:attr(data-tooltip);
  position:absolute;
  left:50%;
  bottom:calc(100% + 9px);
  transform:translateX(-50%);
  width:320px;
  max-width:min(320px, 75vw);
  padding:10px 12px;
  border:1px solid #C9DFE9;
  border-left:4px solid #006F9D;
  border-radius:8px;
  background:#F4F8FA;
  color:#263746;
  font-size:13px;
  font-weight:400;
  line-height:1.45;
  white-space:normal;
  box-shadow:0 4px 14px rgba(24,58,78,.14);
  opacity:0;
  visibility:hidden;
  pointer-events:none;
  z-index:100000;
}
.arat-help:hover::after,
.arat-help:focus::after {
  opacity:1;
  visibility:visible;
}

/* Date picker typography: align RSuite controls with ARAT's DM Sans UI font. */
.rs-picker,
.rs-picker *,
.rs-picker-menu,
.rs-picker-menu *,
.rs-calendar,
.rs-calendar *,
.rs-btn,
.rs-input,
.rs-input-group,
[data-testid="stCustomComponentV2"] .rs-picker,
[data-testid="stCustomComponentV2"] .rs-picker * {
  font-family: 'DM Sans', sans-serif !important;
}
.rs-picker-toggle,
.rs-picker-toggle-text,
.rs-calendar-header,
.rs-calendar-table-cell-content,
.rs-calendar-table-cell-day,
.rs-picker-toolbar button {
  font-family: 'DM Sans', sans-serif !important;
}
</style>
    """,
    unsafe_allow_html=True,
)

st.title("Argo Recovery Assessment Tool (ARAT)")
st.markdown(
    """<div style="display:inline-flex;align-items:center;gap:8px;margin-top:-8px;margin-bottom:12px;">
    <span style="background:#FFF4CC;color:#755600;border:1px solid #E8CF78;border-radius:5px;
    padding:3px 8px;font-size:11px;font-weight:700;letter-spacing:.06em;">DEVELOPMENT</span>
    <span style="color:#607789;font-size:13px;">Version 3.0</span>
    </div>""",
    unsafe_allow_html=True,
)

# Reference costs: editable by each partner in Parameters & Reference Data.
DEFAULT_BASE_COSTS = {"Core": 16645.0, "BGC": 40000.0, "Deep": 36878.0}
DEFAULT_SENSOR_COSTS = {
    "Oxygen optode": 5750.0,
    "Nitrate sensor (SUNA / Deep SUNA)": 26000.0,
    "pH sensor (ISFET)": 15000.0,
    "Chlorophyll fluorescence sensor": 4750.0,
    "Radiometer (downwelling irradiance)": 7000.0,
    "Optical backscatter sensor": 5250.0,
    "Combined dual module (Chlorophyll + Backscatter)": 8000.0,
}
DEFAULT_COMMON_WEIGHTS = {
    "Hull / Pressure Case": 0.20,
    "Buoyancy System": 0.10,
    "Hydraulics": 0.10,
    "Battery System": 0.10,
    "Telemetry & Electronics": 0.15,
    "CTD": 0.15,
}
RFF_DEFAULTS = {
    "Manufacturer Support": {"Full": 1.0, "Limited": 0.6, "None": 0.2},
    "Calibration Available": {"Yes": 1.0, "Limited": 0.7, "No": 0.3},
    "Spare Parts Availability": {"Yes": 1.0, "Partial": 0.6, "No": 0.2},
    "Repair Feasibility": {"High": 1.0, "Medium": 0.6, "Low": 0.3},
}
for k, v in DEFAULT_BASE_COSTS.items(): st.session_state.setdefault(f"base_{k}", v)
for k, v in DEFAULT_SENSOR_COSTS.items(): st.session_state.setdefault(f"sensor_{k}", v)
for k, v in DEFAULT_COMMON_WEIGHTS.items():
    st.session_state.setdefault(f"rfvi_weight_{k}", v)
for k, v in RFF_DEFAULTS.items():
    for option, score in v.items(): st.session_state.setdefault(f"rff_{k}_{option}", score)
for k, v in {"Core":1.0,"BGC":1.5,"Deep":2.0}.items(): st.session_state.setdefault(f"residual_{k}",v)

pages = ["Assessment", "Results", "Methodology", "Parameters & Reference Data"]
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", pages)

score_labels = {0:"0 — Non-functional",1:"1 — Very poor",2:"2 — Poor",3:"3 — Fair",4:"4 — Good",5:"5 — Fully functional"}


def _calculate_current_assessment():
    """Recalculate every ARAT result from the current Assessment widget state."""
    mission = st.session_state.get("a_mission", "BGC")
    allowed = list(DEFAULT_SENSOR_COSTS) if mission == "BGC" else ["Oxygen optode"]
    selected = [s for s in st.session_state.get("a_sensors", []) if s in allowed]
    dual = "Combined dual module (Chlorophyll + Backscatter)"
    if dual in selected:
        selected = [s for s in selected if s not in ["Chlorophyll fluorescence sensor", "Optical backscatter sensor"]]

    float_id = st.session_state.get("a_float_id", "6901249")
    float_model = st.session_state.get("a_float_model", "")
    manufacturer_name = st.session_state.get("a_manufacturer_name", "")
    deployment_date = st.session_state.get("a_deployment_date", date(2019, 7, 20))
    recovery_date = st.session_state.get("a_recovery_date", date(2019, 7, 20))
    age = max(0.0, (recovery_date - deployment_date).days / 365.25)
    recovery_location = st.session_state.get("a_recovery_location", "North Atlantic Ocean")
    technical_status = st.session_state.get("a_status", "Operational with minor issues")
    purchase_unknown = bool(st.session_state.get("a_purchase_unknown", False))
    platform_replacement_cost = float(
        st.session_state.get(f"base_{mission}", DEFAULT_BASE_COSTS[mission])
    )
    purchase_price = (
        platform_replacement_cost if purchase_unknown
        else float(st.session_state.get("a_purchase", 30000.0))
    )
    useful_life = float(st.session_state.get("a_life", 4.77))
    operational_capacity = int(st.session_state.get("a_capacity", 300))
    completed_cycles = int(st.session_state.get("a_cycles", 20))
    maximum_profile_depth = int(st.session_state.get("a_profile_depth", 2000))
    known_anomalies = st.session_state.get("a_anomalies", "None")
    documentation_score = int(st.session_state.get("score_documentation", 3))
    tax_rate = float(st.session_state.get("a_tax", 20.0))

    common_scores = {
        name: int(st.session_state.get(f"score_{name}", 3 if name in ["Hull / Pressure Case", "Telemetry & Electronics"] else 5))
        for name in DEFAULT_COMMON_WEIGHTS
    }
    sensor_scores = {sensor: int(st.session_state.get(f"score_sensor_{sensor}", 5)) for sensor in selected}
    all_scores = {**common_scores, **sensor_scores}

    base_cost = float(st.session_state.get(f"base_{mission}", DEFAULT_BASE_COSTS[mission]))
    sensor_costs = {sensor: float(st.session_state.get(f"sensor_{sensor}", DEFAULT_SENSOR_COSTS[sensor])) for sensor in selected}
    replacement_cost = base_cost + sum(sensor_costs.values())
    common_block_share = base_cost / replacement_cost if replacement_cost else 0.0
    common_weights = {
        name: float(st.session_state.get(f"rfvi_weight_{name}", default))
        for name, default in DEFAULT_COMMON_WEIGHTS.items()
    }
    common_weight_sum = sum(common_weights.values())
    weights = {name: common_block_share * (weight / common_weight_sum) for name, weight in common_weights.items()}
    for sensor, cost in sensor_costs.items():
        weights[sensor] = cost / replacement_cost if replacement_cost else 0.0
    rfvi = (sum(all_scores[key] * weights[key] for key in weights) / 5 * 100) if replacement_cost > 0 else 0.0
    ruf = 100 - ((min(age, useful_life) / useful_life) * 50 + (min(completed_cycles, operational_capacity) / operational_capacity) * 50)

    mapping = {
        criterion: {option: float(st.session_state.get(f"rff_{criterion}_{option}", value)) for option, value in options.items()}
        for criterion, options in RFF_DEFAULTS.items()
    }
    manufacturer = st.session_state.get("a_manufacturer", "None")
    calibration = st.session_state.get("a_calibration", "Yes")
    spares = st.session_state.get("a_spares", "Yes")
    repair = st.session_state.get("a_repair", "Medium")
    rff = (mapping["Manufacturer Support"][manufacturer] + mapping["Calibration Available"][calibration] + mapping["Spare Parts Availability"][spares] + mapping["Repair Feasibility"][repair]) / 4 * 100

    if all(score >= 3 for score in all_scores.values()):
        pathway = "Redeploy"
    elif manufacturer == "None" or calibration == "No" or spares == "No" or repair == "Low":
        pathway = "Retire"
    else:
        pathway = "Refurbish"

    rtv = replacement_cost * (rfvi / 100) * (ruf / 100) * (rff / 100)
    residual_rate = float(st.session_state.get(f"residual_{mission}", {"Core": 1.0, "BGC": 1.5, "Deep": 2.0}[mission]))
    residual_value = purchase_price * residual_rate / 100
    book_value = purchase_price * ((residual_value / purchase_price) ** (min(age, useful_life) / useful_life)) if purchase_price > 0 and residual_value > 0 else 0.0
    import_charges = book_value * tax_rate / 100

    return {
        "float_id": float_id, "float_model": float_model, "manufacturer_name": manufacturer_name,
        "mission_type": mission, "deployment_date": deployment_date, "recovery_date": recovery_date,
        "operational_age": age, "recovery_location": recovery_location,
        "technical_status": technical_status, "purchase_price": purchase_price,
        "purchase_price_is_estimated": purchase_unknown,
        "age": age, "useful_life": useful_life, "operational_capacity": operational_capacity,
        "completed_cycles": completed_cycles, "maximum_profile_depth": maximum_profile_depth,
        "known_anomalies": known_anomalies,
        "base_platform_cost": base_cost, "sensor_costs": sensor_costs, "installed_sensors": selected,
        "current_replacement_cost": replacement_cost, "subsystem_scores": all_scores,
        "documentation_score": documentation_score, "rfvi_weights_used": weights, "rfvi": rfvi,
        "ruf": ruf, "rff": rff, "recovery_pathway": pathway, "residual_technical_value": rtv,
        "residual_value_rate": residual_rate, "book_value": book_value,
        "applicable_tax_rate": tax_rate, "estimated_import_charges": import_charges,
        "manufacturer_support": manufacturer, "calibration_available": calibration,
        "spare_parts_available": spares, "repair_feasibility": repair, "rff_mappings_used": mapping,
    }


if page == "Assessment":
    st.markdown("""<div style="background:#EAF4F8;border:1px solid #C9DFE9;border-left:5px solid #006F9D;border-radius:9px;padding:18px 22px;color:#263746;margin-bottom:18px;"><strong>ARAT (Argo Recovery Assessment Tool)</strong> is a practical decision-support tool that translates the condition of recovered Argo floats into actionable recovery, refurbishment and valuation pathways, supporting informed decision-making.<hr style="border:0;border-top:1px solid #C9DFE9;margin:12px 0;">Enter the information available for the recovered float. Open Results to view the technical and economic evaluation.</div>""", unsafe_allow_html=True)
    st.header("Float Identification")
    id1,id2=st.columns(2)
    with id1:
        float_id=st.text_input("Float WMO ID", "6901249", key="a_float_id")
        float_model=st.text_input("Float Model", "", key="a_float_model")
    with id2:
        manufacturer_name=st.text_input("Manufacturer", "", key="a_manufacturer_name")
        mission=st.selectbox("Mission Type",["Core","BGC","Deep"],index=1,key="a_mission")

    st.divider()
    st.header("Operational History")
    hist1,hist2=st.columns(2)
    with hist1:
        default_deployment_date = date(2019, 7, 20)
        default_recovery_date = date(2019, 7, 20)

        # Keep the application values separate from the Components v2 widget keys.
        # The picker key stores the component result; the a_*_date keys store plain
        # Python date values used by the assessment and passed back as widget values.
        if "a_deployment_date" not in st.session_state or st.session_state["a_deployment_date"] is None:
            st.session_state["a_deployment_date"] = default_deployment_date
        if "a_recovery_date" not in st.session_state or st.session_state["a_recovery_date"] is None:
            st.session_state["a_recovery_date"] = default_recovery_date

        st.markdown('<div class="arat-field-label">Deployment Date</div>', unsafe_allow_html=True)
        selected_deployment_date = date_picker(
            label="",
            value=st.session_state["a_deployment_date"],
            format="yyyy/MM/dd",
            locale="en_GB",
            cleanable=False,
            key="a_deployment_date_picker",
        )
        if selected_deployment_date is not None:
            st.session_state["a_deployment_date"] = selected_deployment_date
        deployment_date = st.session_state["a_deployment_date"]

        # Recovery Date is independent in the widget. Chronology is checked only
        # after both component values have been read.
        st.markdown('<div class="arat-field-label">Recovery Date</div>', unsafe_allow_html=True)
        selected_recovery_date = date_picker(
            label="",
            value=st.session_state["a_recovery_date"],
            format="yyyy/MM/dd",
            locale="en_GB",
            cleanable=False,
            key="a_recovery_date_picker",
        )
        if selected_recovery_date is not None:
            st.session_state["a_recovery_date"] = selected_recovery_date
        recovery_date = st.session_state["a_recovery_date"]

        if recovery_date < deployment_date:
            st.markdown(
                '<div style="background:#EAF4F8;border:1px solid #C9DFE9;'
                'border-left:5px solid #006F9D;border-radius:9px;padding:12px 16px;'
                'color:#35536A;margin:8px 0 12px 0;font-size:0.92rem;">'
                '<strong>Check operational dates:</strong> Recovery Date must be on or '
                'after Deployment Date. Please adjust the dates to calculate a valid '
                'operational age.</div>',
                unsafe_allow_html=True,
            )
            operational_age = 0.0
        else:
            operational_age = (recovery_date - deployment_date).days / 365.25
        age = operational_age  # Retain the existing calculation variable used by RUF and Book Value.
        st.metric("Operational Age (years)", f"{operational_age:.2f}")
    with hist2:
        completed_cycles=st.number_input("Completed Cycles",min_value=0,value=20,step=1,key="a_cycles")
        maximum_profile_depth=st.number_input("Maximum Operating Depth (dbar)",min_value=0,value=2000,step=100,key="a_profile_depth")
        known_anomalies=st.text_area("Known Operational Anomalies", "None",key="a_anomalies")

    st.divider()
    st.header("Operational and Valuation Parameters")
    c1,c2=st.columns(2)
    with c1:
        st.markdown(
            '<div class="arat-field-label">Estimated Useful Life (years) '
            '<span class="arat-help" tabindex="0" '
            'data-tooltip="Reference value based on the average age of floats by type, according to OceanOPS (13 August 2026): Core 6.13 years, Deep 2.48 years and BGC 4.77 years.">?</span></div>',
            unsafe_allow_html=True,
        )
        useful_life=st.number_input(
            "Estimated Useful Life (years)", min_value=0.1, value=4.77,
            step=0.1, key="a_life", label_visibility="collapsed",
        )
    with c2:
        st.markdown(
            '<div class="arat-field-label">Expected Operational Capacity (cycles) '
            '<span class="arat-help" tabindex="0" '
            'data-tooltip="Use the Expected Operational Capacity by Model reference table in the Parameters &amp; Reference Data section to select the expected number of profiles/cycles for the float model and configuration. Enter the corresponding value here.">?</span></div>',
            unsafe_allow_html=True,
        )
        operational_capacity=st.number_input(
            "Expected Operational Capacity (cycles)", min_value=1, value=300,
            step=1, key="a_capacity", label_visibility="collapsed",
        )

    st.divider()
    st.header("Economic Assessment")
    purchase_unknown = st.checkbox(
        "Original acquisition cost unknown", key="a_purchase_unknown"
    )
    if purchase_unknown:
        st.markdown(
            '<div style="background:#EAF4F8;border:1px solid #C9DFE9;'
            'border-left:4px solid #006F9D;border-radius:8px;'
            'padding:11px 14px;color:#263746;margin:6px 0 12px 0;">'
            '<span style="color:#006F9D;font-weight:700;">ⓘ Estimated acquisition cost</span><br>'
            'As the original acquisition cost is unknown, ARAT will use the corresponding '
            '<strong>Current Platform Replacement Cost</strong> defined in the '
            '<em>Parameters &amp; Reference Data</em> section as a proxy value for the '
            'economic assessment.</div>',
            unsafe_allow_html=True,
        )
    purchase_price=st.number_input(
        "Original Purchase Price (€)", min_value=0.0, value=30000.0,
        step=100.0, key="a_purchase", disabled=purchase_unknown,
    )
    # These fields have been removed from Block 1 and will be presented in their agreed blocks.
    # Keep legacy result keys populated until those blocks are implemented.
    recovery_location = st.session_state.get("a_recovery_location", "Not recorded")
    technical_status = st.session_state.get("a_status", "Not recorded")

    st.subheader("Installed additional instrumentation")
    st.caption("CTD is included in every platform and is assessed separately below. Select only additional physical instruments actually installed.")
    allowed=list(DEFAULT_SENSOR_COSTS)
    if mission != "BGC":
        allowed=["Oxygen optode"]
    selected=st.multiselect("Additional instruments",allowed,default=[],key="a_sensors")
    st.markdown(
        "<div style='background:#EAF4F8;border:1px solid #C9DFE9;"
        "border-left:5px solid #006F9D;border-radius:9px;"
        "padding:12px 16px;color:#263746;margin:8px 0 16px 0;'>"
        "<strong>BGC instrumentation – RFVI weighting.</strong> Additional BGC sensors "
        "are assessed individually and weighted according to their respective "
        "replacement costs relative to the total replacement cost of the float. "
        "This approach reflects the economic contribution of each instrument to "
        "the overall technical value assessment. Floats without additional BGC "
        "instrumentation are not penalised for its absence."
        "</div>",
        unsafe_allow_html=True,
    )
    dual="Combined dual module (Chlorophyll + Backscatter)"
    if dual in selected:
        selected=[x for x in selected if x not in ["Chlorophyll fluorescence sensor","Optical backscatter sensor"]]
        st.info("The combined dual module is counted as one physical instrument, one cost and one RFVI score.")
    st.divider()
    st.header("Subsystem Assessment")
    technical_status=st.text_input(
        "Current Technical Status",
        "Operational with minor issues",
        key="a_status",
    )
    st.caption("Score each installed technical component from 0 (non-functional) to 5 (fully functional). Documentation & Traceability is recorded separately and does not contribute to RFVI.")
    st.markdown(
        "<div style='background:#EAF4F8;border:1px solid #C9DFE9;"
        "border-left:5px solid #006F9D;border-radius:9px;"
        "padding:12px 16px;color:#263746;margin:10px 0 16px 0;'>"
        "<strong>Assessment guidance.</strong> Scores should reflect all available evidence, "
        "including the subsystem's performance during the mission and findings from local "
        "inspection after recovery, where feasible. A subsystem should not be considered "
        "faulty solely because it cannot be directly inspected; the assessment should be "
        "based on the evidence available."
        "</div>",
        unsafe_allow_html=True,
    )
    common_scores={}
    labels=list(DEFAULT_COMMON_WEIGHTS)
    left,right=st.columns(2)
    for i,label in enumerate(labels):
        with (left if i%2==0 else right):
            common_scores[label]=st.selectbox(label,list(range(6)),index=3 if label in ["Hull / Pressure Case","Telemetry & Electronics"] else 5,format_func=lambda x:score_labels[x],key=f"score_{label}")
    sensor_scores={}
    if selected:
        st.subheader("Additional Instrument Assessment")
        l,r=st.columns(2)
        for i,sensor in enumerate(selected):
            with (l if i%2==0 else r):
                sensor_scores[sensor]=st.selectbox(sensor,list(range(6)),index=5,format_func=lambda x:score_labels[x],key=f"score_sensor_{sensor}")
    documentation_score=st.selectbox("Documentation & Traceability (qualitative only)",list(range(6)),index=3,format_func=lambda x:score_labels[x],key="score_documentation")
    st.divider()
    st.header("Refurbishment Assessment")
    c1,c2=st.columns(2)
    with c1:
        st.markdown(
            '<div class="arat-field-label">Manufacturer Support '
            '<span class="arat-help" tabindex="0" '
            'data-tooltip="Refers exclusively to the level of technical support provided by the float manufacturer, including technical assistance, troubleshooting and access to manufacturer services. It does not reflect the repair capabilities available locally.">?</span></div>',
            unsafe_allow_html=True,
        )
        manufacturer=st.selectbox(
            "Manufacturer Support",
            ["Full","Limited","None"],
            index=2,
            key="a_manufacturer",
            label_visibility="collapsed",
        )
        calibration=st.selectbox("Calibration Available",["Yes","Limited","No"],index=0,key="a_calibration")
    with c2:
        spares=st.selectbox("Spare Parts Availability",["Yes","Partial","No"],index=0,key="a_spares")
        st.markdown(
            '<div class="arat-field-label">Repair Feasibility '
            '<span class="arat-help" tabindex="0" '
            'data-tooltip="Refers to the actual feasibility of repairing or refurbishing the float, considering both local technical capabilities and, where necessary, access to external or manufacturer support.">?</span></div>',
            unsafe_allow_html=True,
        )
        repair=st.selectbox(
            "Repair Feasibility",
            ["High","Medium","Low"],
            index=1,
            key="a_repair",
            label_visibility="collapsed",
        )
    st.divider()
    st.header("Recovery Decision")
    st.caption(
        "Record the information available before recovery. Operational history and "
        "preliminary transport costs are reused from the relevant Assessment fields."
    )
    st.markdown(
        "<div style='background:#EAF4F8;border:1px solid #C9DFE9;"
        "border-left:5px solid #006F9D;border-radius:9px;"
        "padding:12px 16px;color:#263746;margin:8px 0 16px 0;'>"
        "<strong>Recovery justification:</strong> Before assessing recovery feasibility "
        "and potential value, ensure that a scientific, technical or operational reason "
        "for retrieving the float has been identified and documented. ARAT does not "
        "determine whether recovery is justified or replace the responsible programme's "
        "operational decision.</div>",
        unsafe_allow_html=True,
    )
    known_technical_information = st.text_area(
        "Known Technical Information", "", key="a_known_technical_information",
        placeholder="Record relevant information from mission monitoring, telemetry or technical reports.",
    )
    recovery_col1, recovery_col2 = st.columns(2)
    with recovery_col1:
        st.markdown(
            '<div class="arat-field-label">Recovery Feasibility '
            '<span class="arat-help" tabindex="0" '
            'data-tooltip="Assesses how feasible it is to recover the float under the known operational, logistical and environmental conditions. Consider factors such as recovery location, accessibility, available recovery assets, weather and sea conditions, and operational constraints.">?</span></div>',
            unsafe_allow_html=True,
        )
        recovery_feasibility = st.selectbox(
            "Recovery Feasibility", ["Not assessed", "High", "Medium", "Low"],
            index=0, key="a_recovery_feasibility", label_visibility="collapsed",
        )
    with recovery_col2:
        st.markdown(
            '<div class="arat-field-label">Potential Value '
            '<span class="arat-help" tabindex="0" '
            'data-tooltip="Assesses the potential value of recovering the float, considering its remaining technical and operational value, the possibility of reuse or refurbishment, and the availability of relevant components or instruments. Assess this independently of operational feasibility.">?</span></div>',
            unsafe_allow_html=True,
        )
        potential_value = st.selectbox(
            "Potential Value", ["Not assessed", "High", "Medium", "Low"],
            index=0, key="a_potential_value", label_visibility="collapsed",
        )

    st.divider()
    st.header("Recovery & Transport Assessment")
    st.caption(
        "Record transport costs when information is available. Unknown costs are "
        "kept outside the economic calculations and reported as unavailable."
    )

    # Present the first two transport legs side by side for a more compact layout.
    transport_col1, transport_col2 = st.columns(2)

    # Leg 1: recovery location to laboratory. In-kind means no additional
    # monetary expenditure and is recorded without assigning an imputed value.
    with transport_col1:
        st.subheader("Recovery Location → Laboratory")
        recovery_transport_status = st.selectbox(
            "Recovery Cost Classification",
            ["Unknown", "Estimated", "Actual", "In-kind", "Not applicable"],
            index=0,
            key="a_recovery_transport_status",
        )
        recovery_transport_cost = None
        if recovery_transport_status in ("Estimated", "Actual"):
            recovery_transport_cost = st.number_input(
                "Recovery / Transport Cost (€)", min_value=0.0, value=0.0,
                step=50.0, key="a_recovery_transport_cost",
            )
        elif recovery_transport_status == "In-kind":
            st.caption("Existing resources or operations were used; no additional monetary cost is recorded.")
        elif recovery_transport_status == "Not applicable":
            st.caption("This cost does not apply to the assessment.")

    with transport_col2:
        st.subheader("Laboratory → Manufacturer")
        manufacturer_shipment_required = st.selectbox(
            "Is shipment to the manufacturer required?",
            ["Not yet determined", "No", "Yes"],
            index=0,
            key="a_manufacturer_shipment_required",
        )
        manufacturer_transport_status = "Not applicable"
        manufacturer_transport_cost = None
        return_shipment_authorised = "Not applicable"
        return_transport_status = "Not applicable"
        return_transport_cost = None
        if manufacturer_shipment_required == "Yes":
            manufacturer_transport_status = st.selectbox(
                "Manufacturer shipment cost",
                ["Unknown", "Estimated", "Actual"],
                index=0,
                key="a_manufacturer_transport_status",
            )
            if manufacturer_transport_status in ("Estimated", "Actual"):
                manufacturer_transport_cost = st.number_input(
                    "Laboratory → Manufacturer Cost (€)", min_value=0.0,
                    value=0.0, step=50.0, key="a_manufacturer_transport_cost",
                )

            return_shipment_authorised = st.selectbox(
                "Is return shipment from the manufacturer to the laboratory authorised by the float owner?",
                ["Not yet determined", "No", "Yes"],
                index=0,
                key="a_return_shipment_authorised",
            )

    # Leg 3 is displayed below the two columns, at full width, only when
    # shipment to the manufacturer is required and return is authorised.
    if manufacturer_shipment_required == "Yes":
        if return_shipment_authorised == "Yes":
            st.subheader("Manufacturer → Laboratory")
            return_transport_status = st.selectbox(
                "Return shipment cost",
                ["Unknown", "Estimated", "Actual"],
                index=0,
                key="a_return_transport_status",
            )
            if return_transport_status in ("Estimated", "Actual"):
                return_transport_cost = st.number_input(
                    "Manufacturer → Laboratory Cost (€)", min_value=0.0,
                    value=0.0, step=50.0, key="a_return_transport_cost",
                )
        elif return_shipment_authorised == "No":
            st.caption("Return transport is not included because it has not been authorised by the float owner.")
        else:
            st.caption("The return shipment decision is pending; total transport cost will be marked as incomplete.")

    # Total Transport Cost includes only applicable monetary costs. Unknown
    # applicable costs or pending route decisions make the total incomplete.
    applicable_transport_legs = []
    if recovery_transport_status != "Not applicable":
        applicable_transport_legs.append((recovery_transport_status, recovery_transport_cost))
    transport_decision_pending = manufacturer_shipment_required == "Not yet determined"
    if manufacturer_shipment_required == "Yes":
        applicable_transport_legs.append((manufacturer_transport_status, manufacturer_transport_cost))
        if return_shipment_authorised == "Not yet determined":
            transport_decision_pending = True
        elif return_shipment_authorised == "Yes":
            applicable_transport_legs.append((return_transport_status, return_transport_cost))

    unknown_transport_cost = any(status == "Unknown" for status, _ in applicable_transport_legs)
    estimated_transport_cost = any(status == "Estimated" for status, _ in applicable_transport_legs)
    incomplete_transport = transport_decision_pending or unknown_transport_cost
    total_transport_cost = sum(
        cost or 0.0 for status, cost in applicable_transport_legs
        if status in ("Actual", "Estimated")
    )
    if incomplete_transport:
        total_transport_status = "Incomplete"
    elif estimated_transport_cost:
        total_transport_status = "Estimated"
    else:
        total_transport_status = "Actual"

    st.markdown("**Total Transport Cost**")
    if total_transport_status == "Incomplete":
        st.write(f"Incomplete — known / estimated subtotal: €{total_transport_cost:,.2f}")
        st.caption("This subtotal is not a confirmed total; at least one applicable cost or route decision is unknown or pending.")
    else:
        st.write(f"{total_transport_status}: €{total_transport_cost:,.2f}")
    st.caption(
        "This section is optional and does not affect any ARAT calculations, indicators or assessment results."
    )
    st.caption(
        "Any information entered is recorded for documentation purposes only and included in the generated PDF report. "
        "Completing this section is not required to perform or validate an assessment."
    )

    st.subheader("Customs & Import Assessment")
    st.markdown(
        '<div class="arat-field-label">Applicable Tax Rate (%) '
        '<span class="arat-help" tabindex="0" '
        'data-tooltip="Enter the tax rate applicable to the relevant customs or import charges. Use the rate applicable to the country of import and the specific goods or transaction. If no tax applies, enter 0%.">?</span></div>',
        unsafe_allow_html=True,
    )
    tax_rate=st.number_input(
        "Applicable Tax Rate (%)", min_value=0.0, max_value=100.0,
        value=20.0, step=0.5, key="a_tax", label_visibility="collapsed"
    )

    # RFVI v2.0: the common subsystem block retains v1.0 relative proportions.
    # Its total share is the platform base-cost share; installed additional instruments
    # receive cost-proportional shares of the complete replacement configuration.
    base_cost=float(st.session_state[f"base_{mission}"])
    sensor_costs={s:float(st.session_state[f"sensor_{s}"]) for s in selected}
    replacement_cost=base_cost+sum(sensor_costs.values())
    common_block_share=base_cost/replacement_cost if replacement_cost else 0.0
    common_weights={name:float(st.session_state.get(f"rfvi_weight_{name}",default)) for name,default in DEFAULT_COMMON_WEIGHTS.items()}
    common_weight_sum=sum(common_weights.values())
    weights={name:common_block_share*(w/common_weight_sum) for name,w in common_weights.items()}
    for sensor,cost in sensor_costs.items(): weights[sensor]=cost/replacement_cost if replacement_cost else 0.0
    all_scores={**common_scores,**sensor_scores}
    rfvi=(sum(all_scores[k]*weights[k] for k in weights)/5*100) if replacement_cost>0 else 0.0
    ruf=100-((min(age,useful_life)/useful_life)*50+(min(completed_cycles,operational_capacity)/operational_capacity)*50)
    mapping={criterion:{option:float(st.session_state[f"rff_{criterion}_{option}"]) for option in options} for criterion,options in RFF_DEFAULTS.items()}
    rff=(mapping["Manufacturer Support"][manufacturer]+mapping["Calibration Available"][calibration]+mapping["Spare Parts Availability"][spares]+mapping["Repair Feasibility"][repair])/4*100
    technical_scores=list(all_scores.values())
    if all(score>=3 for score in technical_scores): pathway="Redeploy"
    elif manufacturer=="None" or calibration=="No" or spares=="No" or repair=="Low": pathway="Retire"
    else: pathway="Refurbish"
    rtv=replacement_cost*(rfvi/100)*(ruf/100)*(rff/100)
    residual_rate=float(st.session_state[f"residual_{mission}"])
    purchase_unknown = bool(st.session_state.get("a_purchase_unknown", False))
    if purchase_unknown:
        purchase_price = float(st.session_state[f"base_{mission}"])
    residual_value=purchase_price*residual_rate/100
    book_value=purchase_price*((residual_value/purchase_price)**(min(age,useful_life)/useful_life)) if purchase_price>0 and residual_value>0 else 0.0
    import_charges=book_value*tax_rate/100
    result={"float_id":float_id,"float_model":float_model,"manufacturer_name":manufacturer_name,"mission_type":mission,"deployment_date":deployment_date,"recovery_date":recovery_date,"operational_age":age,"recovery_location":recovery_location,"technical_status":technical_status,"purchase_price":purchase_price,"purchase_price_is_estimated":purchase_unknown,"age":age,"useful_life":useful_life,"operational_capacity":operational_capacity,"completed_cycles":completed_cycles,"maximum_profile_depth":maximum_profile_depth,"known_anomalies":known_anomalies,"known_technical_information":known_technical_information,"recovery_feasibility":recovery_feasibility,"potential_value":potential_value,"base_platform_cost":base_cost,"sensor_costs":sensor_costs,"installed_sensors":selected,"current_replacement_cost":replacement_cost,"subsystem_scores":all_scores,"documentation_score":documentation_score,"rfvi_weights_used":weights,"rfvi":rfvi,"ruf":ruf,"rff":rff,"recovery_pathway":pathway,"residual_technical_value":rtv,"residual_value_rate":residual_rate,"book_value":book_value,"applicable_tax_rate":tax_rate,"estimated_import_charges":import_charges,"manufacturer_support":manufacturer,"calibration_available":calibration,"spare_parts_available":spares,"repair_feasibility":repair,"rff_mappings_used":mapping,
        "recovery_transport_status":recovery_transport_status,
        "recovery_transport_cost":recovery_transport_cost,
        "manufacturer_shipment_required":manufacturer_shipment_required,
        "manufacturer_transport_status":manufacturer_transport_status,
        "manufacturer_transport_cost":manufacturer_transport_cost,
        "return_shipment_authorised":return_shipment_authorised,
        "return_transport_status":return_transport_status,
        "return_transport_cost":return_transport_cost,
        "total_transport_cost":total_transport_cost,
        "total_transport_status":total_transport_status}
    # Results are updated only when the user explicitly validates the current
    # Assessment. This avoids silently carrying forward an older snapshot.
    st.divider()
    st.subheader("Validate Assessment")
    st.caption(
        "After entering or changing assessment data, click the button below "
        "to calculate and save the results. Results will not be updated until "
        "the current inputs are validated."
    )
    # Keep the validation action left-aligned, consistent with the rest of the form.
    if st.button("Validate Inputs & Update Results", type="primary", key="validate_assessment"):
        st.session_state["arat_v2_results"] = result.copy()
        st.session_state["arat_v2_results_validated"] = True
        # Use the same compact HTML disclaimer treatment used throughout ARAT.
        # Avoid Streamlit's native success-alert layout, which adds excessive height.
        st.markdown(
            "<div style='background:#EAF4F8;border:1px solid #C9DFE9;"
            "border-left:5px solid #006F9D;border-radius:9px;"
            "padding:14px 18px;color:#263746;margin:12px 0 18px 0;'>"
            "Assessment validated. Results have been updated."
            "</div>",
            unsafe_allow_html=True,
        )

elif page == "Results":
    # Results displays only the last explicitly validated assessment snapshot.
    # Assessment widget state is not read here because Streamlit may clean up
    # widget keys when those widgets are no longer rendered.
    r = st.session_state.get("arat_v2_results")
    st.header("Assessment Results")
    st.caption("Summary of the latest validated assessment from the Assessment section.")

    if not r:
        st.markdown(
            "<div style='background:#EAF4F8;border:1px solid #C9DFE9;"
            "border-left:5px solid #006F9D;border-radius:9px;"
            "padding:14px 18px;color:#263746;margin:12px 0 18px 0;'>"
            "<strong>Assessment pending.</strong> Complete and validate an assessment "
            "on the Assessment page to display the results here."
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        # Keep the float identity visible, but make the economic outputs the main focus.
        st.subheader("Float Summary")
        c1, c2, c3 = st.columns(3)
        c1.metric("Float ID", r["float_id"])
        c2.metric("Configuration", r["mission_type"])
        c3.metric("Current Replacement Cost", f"€{r['current_replacement_cost']:,.2f}")
        st.caption(
            "Installed additional instruments: "
            + (", ".join(r["installed_sensors"]) if r["installed_sensors"] else "None")
        )

        st.divider()
        st.subheader("Economic Assessment")
        econ1, econ2, econ3 = st.columns(3)
        econ1.metric(
            "Residual Technical Value",
            f"€{r['residual_technical_value']:,.2f}"
            if r.get("residual_technical_value") is not None else "Not available"
        )
        econ2.metric(
            "Book Value",
            f"€{r['book_value']:,.2f}"
            if r.get("book_value") is not None else "Not available"
        )
        econ3.metric(
            "Estimated Import Charges",
            f"€{r['estimated_import_charges']:,.2f}"
            if r.get("estimated_import_charges") is not None else "Not available"
        )
        acquisition_label = (
            "estimated acquisition cost (Current Platform Replacement Cost proxy)"
            if r.get("purchase_price_is_estimated") else "original purchase price"
        )
        st.caption(
            f"Applicable tax rate: {r['applicable_tax_rate']:.2f}% · "
            f"Residual value assumption: {r['residual_value_rate']:.2f}% of {acquisition_label} "
            f"(€{r['purchase_price']:,.2f})."
        )

        st.divider()
        st.subheader("Technical Assessment")
        tech1, tech2, tech3 = st.columns(3)
        tech1.metric("RFVI", f"{r['rfvi']:.2f}%")
        tech2.metric("RUF", f"{r['ruf']:.2f}%")
        tech3.metric("RFF", f"{r['rff']:.2f}%")

        # Keep the RFVI details directly below the RFVI metric, aligned to its column.
        rfvi_detail_cols = st.columns(3)
        with rfvi_detail_cols[0]:
            with st.expander("View RFVI component weights and scores"):
                table_rows = []
                for name, weight in r["rfvi_weights_used"].items():
                    component = html.escape(str(name))
                    score = html.escape(str(r["subsystem_scores"].get(name, "—")))
                    percentage = f"{weight*100:.2f}%"
                    table_rows.append(
                        f"<tr><td>{component}</td><td>{score}</td><td>{percentage}</td></tr>"
                    )
                rfvi_table_html = (
                    '<table class="arat-rfvi-details-table">'
                    '<thead><tr><th>Component</th><th>Score (0–5)</th>'
                    '<th>RFVI Weight</th></tr></thead>'
                    '<tbody>' + "".join(table_rows) + '</tbody></table>'
                )
                st.markdown(rfvi_table_html, unsafe_allow_html=True)

        st.subheader("Recommended Recovery Pathway")
        pathway = r["recovery_pathway"]
        if pathway == "Redeploy":
            pathway_bg, pathway_border, pathway_text, pathway_dot = (
                "#E8F5EE", "#278653", "#155B37", "#278653"
            )
        elif pathway == "Refurbish":
            pathway_bg, pathway_border, pathway_text, pathway_dot = (
                "#FFF5D9", "#C58A00", "#765400", "#D99A00"
            )
        else:
            pathway_bg, pathway_border, pathway_text, pathway_dot = (
                "#FCEBEC", "#C94B50", "#8B252B", "#C94B50"
            )
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:14px;
                        background:{pathway_bg};border:1px solid {pathway_border};
                        border-left:6px solid {pathway_border};border-radius:10px;
                        padding:18px 22px;margin:8px 0 12px 0;">
              <span style="display:inline-block;width:15px;height:15px;
                           border-radius:50%;background:{pathway_dot};"></span>
              <span style="font-size:1.12rem;font-weight:800;
                           letter-spacing:0.03em;color:{pathway_text};">
                {pathway.upper()}
              </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if pathway == "Redeploy":
            pathway_reason = (
                "All assessed technical component scores are equal to or above 3."
            )
        elif pathway == "Refurbish":
            pathway_reason = (
                "At least one assessed technical component score is below 3, "
                "but refurbishment is considered feasible."
            )
        else:
            pathway_reason = (
                "Refurbishment is not considered feasible under the specified criteria."
            )
        st.caption(pathway_reason)
        st.markdown(
            """
            <div style="background:#EAF4F8;border:1px solid #C9DFE9;
                        border-left:5px solid #006F9D;border-radius:10px;
                        padding:18px 22px;margin:16px 0 18px 0;color:#263746;">
              <div style="font-weight:800;color:#00577D;margin-bottom:8px;">
                Important – Interpretation of the Recommended Recovery Pathway
              </div>
              <p style="margin:0 0 16px 0;">
                This recommendation is generated using a separate rule-based
                assessment of technical subsystem condition and refurbishment
                feasibility. It is not derived from the calculated RFVI, RUF or
                RFF percentages, and it does not account for economic viability,
                residual technical value, book value or potential import costs.
                The underlying technical and refurbishment inputs may also
                contribute to other indicators, but the pathway is determined
                independently from their calculated values.
              </p>
              <p style="margin:0;">
                Therefore, the pathway should not be interpreted as an overall
                decision on whether recovery is worthwhile. Review all technical
                and economic indicators together and apply your own operational
                and economic judgement before making a final decision.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()
        st.subheader("Download Assessment Report")
        st.markdown(
            """
            <div style="background:#EAF4F8;border:1px solid #C9DFE9;
                        border-left:5px solid #006F9D;border-radius:10px;
                        padding:15px 19px;margin:6px 0 16px 0;color:#263746;">
              <div style="font-weight:800;color:#00577D;margin-bottom:6px;">
                Assessment session and data storage
              </div>
              Assessment data are available only during the current session.
              ARAT does not permanently store or centrally share your assessment.
              Download and retain a copy if you need a record of the assessment.
            </div>
            """,
            unsafe_allow_html=True,
        )
        safe_float_id = "".join(
            character if character.isalnum() or character in ("-", "_") else "_"
            for character in str(r.get("float_id") or "assessment")
        )
        export_rows = [
            ("Float ID", r.get("float_id")),
            ("Known Technical Information", r.get("known_technical_information")),
            ("Recovery Feasibility", r.get("recovery_feasibility")),
            ("Potential Value", r.get("potential_value")),
            ("Configuration", r.get("mission_type")),
            ("Installed additional instruments", ", ".join(r.get("installed_sensors", [])) or "None"),
            ("Current Replacement Cost (€)", r.get("current_replacement_cost")),
            ("Residual Technical Value (€)", r.get("residual_technical_value")),
            ("Book Value (€)", r.get("book_value")),
            ("Applicable Tax Rate (%)", r.get("applicable_tax_rate")),
            ("Estimated Import Charges (€)", r.get("estimated_import_charges")),
            ("RFVI (%)", r.get("rfvi")),
            ("RUF (%)", r.get("ruf")),
            ("RFF (%)", r.get("rff")),
            ("Recommended Recovery Pathway", r.get("recovery_pathway")),
            ("Recovery Location → Laboratory status", r.get("recovery_transport_status")),
            ("Recovery Location → Laboratory cost (€)", r.get("recovery_transport_cost")),
            ("Laboratory → Manufacturer status", r.get("manufacturer_transport_status") if r.get("manufacturer_shipment_required") == "Yes" else r.get("manufacturer_shipment_required")),
            ("Laboratory → Manufacturer cost (€)", r.get("manufacturer_transport_cost")),
            ("Manufacturer → Laboratory status", r.get("return_transport_status") if r.get("return_shipment_authorised") == "Yes" else r.get("return_shipment_authorised")),
            ("Manufacturer → Laboratory cost (€)", r.get("return_transport_cost")),
            ("Total Transport Cost Status", r.get("total_transport_status")),
            ("Total Transport Cost (€)", r.get("total_transport_cost")),
        ]
        import pandas as pd
        csv_data = pd.DataFrame(export_rows, columns=["Assessment item", "Result"]).to_csv(index=False)
        download_col1, download_col2 = st.columns(2)
        with download_col1:
            st.download_button(
                label="Download assessment data (CSV)",
                data=csv_data,
                file_name=f"ARAT_v3_{safe_float_id}_assessment.csv",
                mime="text/csv",
                use_container_width=True,
                type="primary",
            )
        with download_col2:
            st.download_button(
                label="Download assessment report (PDF)",
                data=_build_assessment_pdf(r),
                file_name=f"ARAT_v3_{safe_float_id}_assessment.pdf",
                mime="application/pdf",
                use_container_width=True,
                type="primary",
            )

elif page == "Methodology":
    st.header("Methodology")
    st.markdown(
        "This section describes the definitions, calculation methods and "
        "decision logic currently implemented in ARAT v3.0. It explains how "
        "the technical indicators, recovery pathway and supporting valuation "
        "and logistics assessments are derived."
    )

    st.divider()
    st.subheader("Scientific and Operational Justification for Recovery")
    st.write(
        "Argo floats are deployed primarily to provide sustained observations of "
        "the ocean. Their recovery should therefore be supported by a justified "
        "scientific, technical or operational rationale and should not compromise "
        "the continuity of planned ocean observations without appropriate "
        "consideration. The technical and economic indicators provided by ARAT "
        "assess the potential value and feasibility of recovery, but do not establish "
        "whether recovery is scientifically or operationally warranted. In particular, "
        "a favourable recovery assessment should not, on its own, be interpreted as "
        "a reason to retrieve an actively functioning float with substantial expected "
        "operational life remaining. Recovery decisions should consider the float's "
        "ongoing contribution to ocean observations, the availability of alternative "
        "observation coverage, and the specific circumstances motivating its retrieval."
    )

    st.divider()
    st.subheader("1. Residual Functional Value Index (RFVI)")
    st.markdown("**What does it measure?**")
    st.write(
        "The RFVI gives an overall picture of the recovered float's technical "
        "condition. It combines the scores assigned to the six common platform "
        "components — hull / pressure case, buoyancy, hydraulics, battery, "
        "telemetry and electronics, and CTD sensor — together with each "
        "additional physical instrument installed. CTD is included in every "
        "configuration. In BGC-Argo configurations, additional biogeochemical "
        "sensors (such as oxygen, nitrate, pH, chlorophyll fluorescence and "
        "optical backscatter sensors) are assessed individually. Only "
        "instruments actually installed on the float are included; instruments "
        "that are not part of its configuration are excluded. Each assessed "
        "component contributes according to its calculated weight, and the "
        "result is expressed on a 0–100 scale."
    )
    st.markdown("**Why does it matter?**")
    st.write(
        "A recovered float may look intact but still have problems in one or "
        "more internal systems or scientific instruments. The RFVI helps "
        "summarise its condition and highlights whether technical inspection, "
        "maintenance or repair may be needed. The weighting approach also "
        "reflects the relative reference costs of the platform and the "
        "additional instruments installed."
    )
    st.markdown("**How should I interpret the result?**")
    st.write(
        "A higher RFVI means that the assessed components are generally in "
        "better condition. A lower score indicates more significant technical "
        "issues. The six common components share the platform's proportion of "
        "the current replacement cost; their six user-editable relative weights "
        "are normalised within that share. Each installed additional instrument, "
        "including BGC sensors, receives a weight equal to its reference "
        "replacement cost divided by the total replacement cost of the float. "
        "Consequently, a float is not penalised for an instrument that is not "
        "part of its configuration. All component weights together sum to 100%. "
        "A combined dual module is treated as one physical instrument, with one "
        "score and one reference cost. Documentation & Traceability is assessed "
        "separately and does not contribute to the RFVI."
    )
    st.latex(r"RFVI=\frac{\sum_i(S_i\times W_i)}{5}\times100")
    st.write(
        "where Sᵢ is the score assigned to component i (on a 0–5 scale) and "
        "Wᵢ is its normalised weight (expressed as a fraction of 1). A score "
        "of 0 represents a non-functional component; a score of 5 represents "
        "a fully functional component."
    )

    st.divider()
    st.subheader("2. Residual Usage Factor (RUF)")
    st.markdown("**What does it measure?**")
    st.write(
        "The RUF estimates how much of the float's expected operational use "
        "may still remain. It considers both the float's age and the number "
        "of completed profiling cycles, comparing them with its estimated "
        "useful life and expected operational capacity. Age and completed "
        "cycles each contribute 50% to the calculation."
    )
    st.markdown("**Why does it matter?**")
    st.write(
        "Two floats of the same age may have had very different levels of "
        "use. For example, a float that has completed relatively few profiles "
        "may have more operational use remaining than one that has completed "
        "many profiles. Looking at age and cycles together gives a more useful "
        "indication than looking at age alone."
    )
    st.markdown("**How should I interpret the result?**")
    st.write(
        "A higher RUF indicates more estimated operational use remaining. "
        "A lower score indicates that a larger share of the expected service "
        "life or profiling capacity has already been used. It is an indicative "
        "estimate, not a prediction of the exact date when a float will fail."
    )
    st.latex(
        r"RUF=100-\left[\frac{\min(Age,Life)}{Life}\times50+"
        r"\frac{\min(Cycles,Capacity)}{Capacity}\times50\right]"
    )

    st.divider()
    st.subheader("3. Refurbishment Feasibility Factor (RFF)")
    st.markdown("**What does it measure?**")
    st.write(
        "The RFF indicates how favourable the conditions are for restoring a "
        "recovered float to operational condition. It considers four practical "
        "aspects: manufacturer support, calibration availability, spare-parts "
        "availability and repair feasibility. Each response is assigned a "
        "score, and the four scores are averaged and expressed on a 0–100 scale."
    )
    st.markdown("**Why does it matter?**")
    st.write(
        "A float may have technical problems but still be possible to repair. "
        "However, refurbishment can be difficult if the manufacturer no longer "
        "provides support, calibration is unavailable, spare parts cannot be "
        "obtained or the repair itself is not feasible."
    )
    st.markdown("**How should I interpret the result?**")
    st.write(
        "A higher RFF means that the conditions for refurbishment are more "
        "favourable. A lower score points to greater obstacles to restoring "
        "the float. A high score does not guarantee that refurbishment will "
        "be technically successful or economically worthwhile."
    )
    st.latex(r"RFF=\frac{F_1+F_2+F_3+F_4}{4}\times100")

    st.divider()
    st.subheader("4. Residual Technical Value (€)")
    st.markdown("**What does it measure?**")
    st.write(
        "The Residual Technical Value (RTV) estimates how much technical value "
        "a recovered float retains compared with the cost of replacing it "
        "with an equivalent new float. It combines the current replacement "
        "cost — calculated as the platform base cost plus the reference cost "
        "of the additional instruments installed — with the RFVI, RUF and RFF "
        "indicators."
    )
    st.markdown("**Why does it matter?**")
    st.write(
        "The price of a new float alone does not tell us what a recovered float "
        "is still worth technically. Its condition, remaining expected use and "
        "the possibility of refurbishment all affect the value it may retain. "
        "RTV brings these aspects together in one indicative estimate."
    )
    st.markdown("**How should I interpret the result?**")
    st.write(
        "A higher RTV means that the float retains a greater estimated "
        "proportion of its current replacement value, based on its technical "
        "condition, remaining operational life and recovery reliability. "
        "A lower RTV indicates that one or more of these factors reduce its "
        "estimated residual technical value. RTV is a technical valuation "
        "indicator, not a second-hand market price or a complete measure of "
        "recovery profitability. Transportation, mobilisation and other "
        "logistics costs are not included."
    )
    st.latex(
        r"\text{Residual Technical Value}=\text{Current Replacement Cost}"
        r"\times\text{RFVI}\times\text{RUF}\times\text{RFF}"
    )
    st.write(
        "RFVI, RUF and RFF are used as fractions of 100 in this calculation. "
        "For example, an indicator value of 80% is entered as 0.80."
    )

    st.divider()
    st.subheader("5. Recommended Recovery Pathway")
    st.write(
        "Provides an automatic recommendation for the future management of "
        "the recovered float. It is determined directly from the individual "
        "technical component scores and the four refurbishment-feasibility "
        "inputs. It is not calculated from the RFVI, RUF, RFF or RTV composite "
        "indicators, and it does not incorporate transport costs, Book Value "
        "or estimated import charges. The recommendation therefore remains "
        "a separate decision-support output rather than a combined score."
    )
    st.markdown(
        "- **Redeploy:** all assessed technical component scores are ≥3.\n"
        "- **Refurbish:** one or more assessed technical component scores are "
        "below 3, but refurbishment remains feasible.\n"
        "- **Retire:** refurbishment is not considered feasible."
    )
    st.markdown(
        "**Documentation & Traceability** is retained as a qualitative "
        "assessment only and does not affect the automatic pathway recommendation."
    )
    st.markdown(
        "<div style='background:#EAF4F8;border:1px solid #C9DFE9;"
        "border-left:5px solid #006F9D;border-radius:9px;"
        "padding:14px 18px;color:#263746;margin:12px 0 18px 0;'>"
        "This output is intended as a decision-support recommendation, "
        "rather than a substitute for expert technical assessment.</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "**Refurbishment feasibility criteria:** when one or more technical "
        "component scores are below 3, the pathway is set to **Refurbish** "
        "unless at least one of the following conditions is met: manufacturer "
        "support is “None”, calibration is “No”, spare-parts availability is "
        "“No”, or repair feasibility is “Low”. If any of these conditions is "
        "met, the pathway is set to **Retire**. If all assessed technical "
        "component scores are at least 3, the pathway is **Redeploy**."
    )

    st.divider()
    st.subheader("6. Book Value (€)")
    st.write(
        "Book Value provides a transparent and traceable reference value for "
        "customs valuation where import duties or taxes are applicable. "
        "Returned Goods relief may apply where the relevant customs conditions "
        "are fulfilled. The Book Value is calculated using an exponential "
        "depreciation model, based on the original purchase price, residual "
        "value, estimated useful life and current age of the float. This provides "
        "institutions with a traceable and methodologically justified value to "
        "declare to customs authorities, rather than relying on an arbitrary "
        "estimation of the recovered float's value. The calculated Book Value "
        "therefore provides a documented basis for customs valuation, while "
        "its final acceptance remains subject to the applicable customs rules "
        "and the competent customs authority."
    )
    st.latex(r"V_t=V_0\left(\frac{V_r}{V_0}\right)^{t/T}")
    st.write(
        "where Vₜ is the Book Value at the time of assessment; V₀ is the "
        "original purchase price; Vᵣ is the residual value, calculated as "
        "the selected residual-value percentage of the original purchase "
        "price; t is the float's operational age in years, capped at its "
        "estimated useful life; and T is the estimated useful life in years."
    )

    st.divider()
    st.subheader("7. Operational Use Assumption")
    st.write(
        "ARAT intentionally uses completed profiles as a simplified proxy for "
        "cumulative operational use. Although profiling depth influences the "
        "energy consumption and mechanical stress associated with each cycle, "
        "incorporating depth-dependent energy budgets would require a platform- "
        "and mission-specific model beyond the scope of the current "
        "technical-economic assessment."
    )

    st.divider()
    st.subheader("8. Customs & Import Assessment")
    st.write(
        "The ARAT Assessment sheet defines the Applicable Tax Rate as an "
        "estimated effective tax rate applicable to the specific import case, "
        "based on the relevant national customs and tax rules. It is not a "
        "universal EU rate and may include applicable import duties and taxes."
    )
    st.write(
        "Estimated Import Charges are calculated from Book Value and the "
        "Applicable Tax Rate. This is an indicative estimate and may vary "
        "according to the applicable customs valuation, national rules and "
        "any exemptions or reliefs."
    )
    st.latex(
        r"\text{Estimated Import Charges}=\text{Book Value}"
        r"\times\frac{\text{Applicable Tax Rate}}{100}"
    )

    st.divider()
    st.subheader("9. Recovery & Transport Assessment")
    st.write(
        "The Recovery & Transport Assessment records the availability and value "
        "of three potential transport legs: from the recovery location to the "
        "laboratory, from the laboratory to the manufacturer when required, "
        "and return transport from the manufacturer to the laboratory when "
        "authorised by the float owner."
    )
    st.write(
        "Each applicable transport leg is classified as Actual, Estimated or "
        "Unknown. The recovery leg also allows In-kind, which records the use of "
        "existing resources without assigning an imputed monetary value, and "
        "Not applicable, which excludes that leg from the total. The manufacturer "
        "shipment can be marked as required, not required or not yet determined. "
        "When shipment is required, the owner's authorisation for return transport "
        "is recorded separately; a return leg is included only when authorised. "
        "Total Transport Cost is the sum of the applicable transport-leg costs "
        "only. It is not a total recovery or refurbishment cost. Unknown applicable "
        "costs or pending route decisions make Total Transport Cost Incomplete; "
        "the known / estimated subtotal is still displayed but is not presented "
        "as a confirmed total. Unknown costs are never treated as zero. This "
        "transport assessment is optional and does not affect the technical "
        "indicators or Recommended Recovery Pathway."
    )

    st.divider()
    st.subheader("10. Scope and Limitations")
    st.write(
        "Total Transport Cost is a logistics subtotal covering the applicable "
        "transport legs; it must not be interpreted as the overall cost of "
        "recovering and refurbishing a float. It is reported as Actual, Estimated "
        "or Incomplete and remains separate from the technical and valuation "
        "indicators. It does not alter RFVI, RUF, RFF, RTV, Book Value or the "
        "Recommended Recovery Pathway. When transport information is incomplete, "
        "the known / estimated subtotal is shown without implying that it is the "
        "final transport total. Reference costs used to estimate replacement "
        "cost are indicative and may be adjusted by each partner."
    )

else:
    st.header("Parameters & Reference Data")
    st.caption("Reference costs and scoring mappings can be adjusted by each partner. Changes apply to subsequent assessments in this session.")
    st.markdown(
        """<div style="background:#FFF7DB;border:1px solid #EAD98A;border-left:5px solid #D5A900;border-radius:9px;padding:14px 20px;color:#51451B;margin:14px 0 20px 0;">
        <strong>Important:</strong> RFVI weights directly influence the technical assessment, Residual Technical Value and related outputs. Define and validate them with the float manufacturer or relevant technical experts. Modify them cautiously and document any changes.
        </div>""",
        unsafe_allow_html=True,
    )
    st.subheader("Current Platform Replacement Costs (€)")
    st.caption(
        "Enter the current purchase price of a new platform of each type "
        "(Core, BGC or Deep), excluding additional instruments. These costs "
        "are used to calculate RFVI weights and the current replacement cost "
        "of the recovered float."
    )
    c1,c2,c3=st.columns(3)
    for col,mission in zip([c1,c2,c3],["Core","BGC","Deep"]):
        with col:
            st.number_input(
                f"{mission} current platform replacement cost (€)",
                min_value=0.0,step=100.0,key=f"base_{mission}"
            )
    st.subheader("Current New Instrument Reference Costs (€)")
    st.caption(
        "Enter the current purchase price of each instrument when purchased "
        "new. These reference costs are used to calculate RFVI weights and "
        "the current replacement cost of the recovered float."
    )
    for sensor in DEFAULT_SENSOR_COSTS:
        st.number_input(
            f"{sensor} — current new purchase price (€)",
            min_value=0.0,step=100.0,key=f"sensor_{sensor}"
        )
    st.subheader("Residual Value at End of Estimated Useful Life")
    st.write(
        "Set the residual value as a percentage of the original purchase price. "
        "The selected percentage is used in the exponential Book Value "
        "depreciation formula according to the float mission type."
    )
    c1,c2,c3=st.columns(3)
    for col,mission in zip([c1,c2,c3],["Core","BGC","Deep"]):
        with col: st.number_input(f"{mission} residual value (%)",min_value=0.0,max_value=100.0,step=0.1,key=f"residual_{mission}")
    st.markdown(
        """<div style="background:#EAF4F8;border:1px solid #C9DFE9;border-left:5px solid #006F9D;border-radius:9px;padding:14px 20px;color:#263746;margin-top:18px;">
        <strong>Workbook defaults:</strong> Core = 1.0%, BGC = 1.5%, Deep = 2.0%. Each partner can modify these values to reflect its own valuation criteria.
        </div>""",
        unsafe_allow_html=True,
    )
    st.subheader("RFVI Common Subsystem Weights")
    st.caption(
        "Adjust the relative importance of the six common platform subsystems. "
        "These values are normalised automatically, so they do not need to sum to 1.00. "
        "The common subsystem block retains the platform-cost share of the total replacement cost; "
        "additional instruments continue to receive individual weights proportional to their replacement costs."
    )
    weight_cols = st.columns(3)
    for index, (subsystem, default_weight) in enumerate(DEFAULT_COMMON_WEIGHTS.items()):
        with weight_cols[index % 3]:
            st.number_input(
                subsystem,
                min_value=0.01,
                max_value=1.0,
                step=0.05,
                format="%.2f",
                key=f"rfvi_weight_{subsystem}",
            )
    current_weight_sum = sum(
        float(st.session_state[f"rfvi_weight_{subsystem}"])
        for subsystem in DEFAULT_COMMON_WEIGHTS
    )
    st.caption(f"Sum of relative RFVI subsystem weights: {current_weight_sum:.2f} (automatically normalised for calculation).")

    st.subheader("RFF Scoring Mappings")
    for criterion,options in RFF_DEFAULTS.items():
        st.markdown(f"**{criterion}**")
        cols=st.columns(len(options))
        for col,(option,default) in zip(cols,options.items()):
            with col: st.number_input(f"{option}",min_value=0.0,max_value=1.0,step=0.05,key=f"rff_{criterion}_{option}")
    st.markdown(
        """<div style="background:#EAF4F8;border:1px solid #C9DFE9;border-left:5px solid #006F9D;border-radius:9px;padding:14px 20px;color:#263746;margin-top:18px;">
        Parameter changes are held in the current Streamlit session. They are not permanently saved or shared automatically with other partners.
        </div>""",
        unsafe_allow_html=True,
    )


# ============================================================
# ============================================================
    # EXPECTED OPERATIONAL CAPACITY REFERENCE TABLE
    # Restored from the ARAT v1.0 Operational_Capacity_by_model worksheet.
    # These references support the Expected Operational Capacity input used by RUF.
    # ============================================================
    st.divider()
    st.subheader("Expected Operational Capacity by Model")
    st.caption(
        "Reference capacities and supporting evidence transcribed from the ARAT v1.0 "
        "Operational_Capacity_by_model worksheet. Use the row matching the float model "
        "and operating configuration to inform the Expected Operational Capacity "
        "(cycles) entered in Assessment. These are reference estimates, not universal limits."
    )
    capacity_data = [
        ['Core – NKE ARVOR-L', 'TS, 2000 m, average CTD acquisition', 190, 'NKE – ARVOR-L', 'Manufacturer specification', 'https://nke-instrumentation.com/wp-content/uploads/2018/01/ARVOR-L_UK2.pdf'],
        ['Core – NKE ARVOR-L', 'TS, 2000 m, in ECO Ifremer mode', 250, 'NKE – ARVOR-L', 'Manufacturer specification', 'https://nke-instrumentation.com/wp-content/uploads/2018/01/ARVOR-L_UK2.pdf'],
        ['Core – NKE ARVOR-I', 'TS, 2000 m', 300, 'NKE – ARVOR-I', 'Manufacturer specification', 'https://nke-instrumentation.com/produit/arvor-i/?utm_source=chatgpt.com'],
        ['Core – NKE ARVOR DO-I', 'TS + DO, 2000 m', 300, 'NKE – ARVOR DO-I', 'Manufacturer specification', 'https://nke-instrumentation.com/produit/arvor-do-i/?utm_source=chatgpt.com'],
        ['Deep – NKE Deep-Arvor', 'CTD, 4000 m', 150, 'NKE – Deep-Arvor', 'Manufacturer specification', 'https://nke-instrumentation.com/produit/deep-arvor/?utm_source=chatgpt.com'],
        ['Deep – NKE Deep-Arvor', 'CTD + DO, 4000 m, continuous pumping', 130, 'AMS Journals', 'Peer-reviewed technical study / energy-budget assessment', 'https://journals.ametsoc.org/view/journals/atot/33/5/jtech-d-15-0214_1.xml?utm_source=chatgpt.com'],
        ['Deep – NKE Deep-Arvor', 'Spot sampling, 4000 m', 200, 'Frontiers', 'Technical/energy specification', 'https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2020.577446/full?utm_source=chatgpt.com'],
        ['BGC – NKE PROVOR CTS4', 'Standard BGC, 6 core variables', 181, 'Euro-Argo ERIC', 'Ifremer/Euro-Argo configuration estimate', 'https://euroargodev.github.io/techworkshop/assets/slides/03_Herve_Claustre.pdf?utm_source=chatgpt.com'],
        ['BGC – NKE PROVOR CTS4', 'BBP + Chl-a, metric resolution', 207, 'Euro-Argo ERIC', 'Ifremer/Euro-Argo configuration estimate', 'https://euroargodev.github.io/techworkshop/assets/slides/03_Herve_Claustre.pdf?utm_source=chatgpt.com'],
        ['BGC – NKE PROVOR CTS4', 'Standard + UVP', 180, 'Euro-Argo ERIC', 'Ifremer/Euro-Argo configuration estimate', 'https://euroargodev.github.io/techworkshop/assets/slides/03_Herve_Claustre.pdf?utm_source=chatgpt.com'],
        ['BGC – NKE PROVOR CTS4', '1 profile at 2000 m every 3 cycles; others at 1000 m', 213, 'Euro-Argo ERIC', 'Ifremer/Euro-Argo configuration estimate', 'https://euroargodev.github.io/techworkshop/assets/slides/03_Herve_Claustre.pdf?utm_source=chatgpt.com'],
        ['BGC – NKE PROVOR CTS4', 'BBP + Chl-a metric resolution, mixed-depth configuration', 207, 'Euro-Argo ERIC', 'Ifremer/Euro-Argo configuration estimate', 'https://euroargodev.github.io/techworkshop/assets/slides/03_Herve_Claustre.pdf?utm_source=chatgpt.com'],
        ['BGC – NKE PROVOR CTS4', '(+)UVP, mixed-depth configuration', 180, 'Euro-Argo ERIC', 'Ifremer/Euro-Argo configuration estimate', 'https://euroargodev.github.io/techworkshop/assets/slides/03_Herve_Claustre.pdf?utm_source=chatgpt.com'],
        ['BGC – NKE PROVOR CTS4', '2000 m, specific energy-budget configuration', 327, 'Frontiers', 'Energy-budget estimate', 'https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2019.00502/full?utm_source=chatgpt.com'],
        ['BGC – UW SOCCOM APEX', '2000 m, specific BGC configuration', 262, 'Frontiers', 'Energy-budget estimate', 'https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2019.00502/full?utm_source=chatgpt.com'],
    ]
    # Render as a light, v1.0-style HTML table, preserving the clickable
    # source references from the original ARAT v1.0 implementation.
    import html as _html
    
    _capacity_rows_html = []
    for _mission, _configuration, _cycles, _source, _evidence, _source_url in capacity_data:
        _safe_source = _html.escape(str(_source), quote=True)
        _safe_evidence = _html.escape(str(_evidence), quote=True)
        _safe_url = _html.escape(str(_source_url), quote=True)
        _source_link = (
            f'<a class="capacity-source-link" href="{_safe_url}" '
            f'target="_blank" rel="noopener noreferrer">{_safe_source}</a>'
        )
        _capacity_rows_html.append(
            "<tr>"
            f"<td>{_html.escape(str(_mission))}</td>"
            f"<td>{_html.escape(str(_configuration))}</td>"
            f'<td class="capacity-number">{int(_cycles)}</td>'
            f'<td><span class="capacity-source">{_source_link}</span>'
            f'<span class="capacity-evidence">{_safe_evidence}</span></td>'
            "</tr>"
        )
    
    
    st.markdown(
        """
        <style>
        .arat-capacity-table-wrap {
            width: 100%; overflow-x: auto; margin: 0.35rem 0 0.8rem 0;
            border: 1px solid #D5E0E5 !important;
            border-radius: 4px; background: #FFFFFF;
            box-shadow: none !important; outline: none !important;
        }
        /* Isolate this table from the application's global Streamlit table rules. */
        [data-testid="stMarkdownContainer"] .arat-capacity-table-wrap table.arat-capacity-table,
        [data-testid="stMarkdownContainer"] .arat-capacity-table-wrap table.arat-capacity-table thead,
        [data-testid="stMarkdownContainer"] .arat-capacity-table-wrap table.arat-capacity-table tbody,
        [data-testid="stMarkdownContainer"] .arat-capacity-table-wrap table.arat-capacity-table tr {
            width: 100%; border: 0 !important; outline: 0 !important;
            border-radius: 0 !important; box-shadow: none !important;
            border-collapse: collapse !important; background: #FFFFFF;
        }
        [data-testid="stMarkdownContainer"] .arat-capacity-table-wrap table.arat-capacity-table {
            color: #18384B; font-size: 0.96rem; line-height: 1.55;
            table-layout: auto;
        }
        .arat-capacity-table thead th {
            background: #E8F3F7 !important; color: #18384B !important; font-weight: 700;
            text-align: left; padding: 15px 18px;
            border: 0 !important; border-right: 1px solid #C9D8DF !important;
            border-bottom: 1px solid #C9D8DF !important;
        }
        .arat-capacity-table thead th:last-child,
        .arat-capacity-table tbody td:last-child { border-right: 0 !important; }
        .arat-capacity-table tbody td {
            background: #FFFFFF !important; color: #18384B !important; padding: 14px 18px;
            vertical-align: middle; border: 0 !important;
            border-right: 1px solid #D5E0E5 !important;
            border-bottom: 1px solid #E1E8EB !important;
        }
        .arat-capacity-table tbody tr:last-child td {
            border-bottom: 0 !important;
        }
        .arat-capacity-table .capacity-number {
            text-align: left; font-weight: 700; white-space: nowrap;
        }
        .arat-capacity-table .capacity-source {
            display: block; color: #08799B; font-weight: 700;
        }
        .arat-capacity-table .capacity-source-link {
            color: #08799B !important; font-weight: 700;
            text-decoration: underline; text-decoration-color: #08799B;
            text-underline-offset: 2px;
        }
        .arat-capacity-table .capacity-source-link:hover {
            color: #006F9D !important; text-decoration-thickness: 2px;
        }
        .arat-capacity-table .capacity-evidence {
            display: block; color: #365466; font-size: 0.88rem; margin-top: 2px;
        }
        </style>
        <div class=\"arat-capacity-table-wrap\">
          <table class=\"arat-capacity-table\">
            <thead><tr>
              <th>Mission / Platform</th>
              <th>Configuration / Depth</th>
              <th>Expected Profiles / Cycles</th>
              <th>Evidence Type</th>
            </tr></thead>
            <tbody>""" + "".join(_capacity_rows_html) + """</tbody>
          </table>
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    st.caption(
        "Calculation note: the RUF uses the Expected Operational Capacity value entered "
        "in Assessment together with Completed Cycles. This reference table documents "
        "the evidence base for choosing that input; it does not silently override the "
        "user-entered value."
    )

st.markdown("<div style='margin-top:42px;padding-top:14px;border-top:1px solid #D8E2E9;color:#607789;font-size:12px;'>ARAT v3.0 — DEVELOPMENT · Transport costs are recorded separately and are not included in existing economic indicators.</div>",unsafe_allow_html=True)

# EURO-ARGO ONE / EUROPEAN UNION BRANDING
# Original embedded logos restored from ARAT v1.0.
# ============================================================
_eu_funding_logo = "data:image/webp;base64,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"
_euro_argo_one_logo = "data:image/webp;base64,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"

# Project logo in sidebar navigation
st.sidebar.markdown(
    f"""
    <div class="arat-sidebar-project-logo">
        <img src="{_euro_argo_one_logo}" alt="Euro-Argo ONE project logo">
    </div>
    """,
    unsafe_allow_html=True,
)

# Project logo and EU funding acknowledgement at the bottom of the app
st.markdown(
    f"""
    <div class="arat-footer">
        <img class="arat-footer-project"
             src="{_euro_argo_one_logo}"
             alt="Euro-Argo ONE project logo">
        <img class="arat-footer-eu"
             src="{_eu_funding_logo}"
             alt="Funded by the European Union">
    </div>
    """,
    unsafe_allow_html=True,
)
