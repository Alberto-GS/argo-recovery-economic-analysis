from datetime import date
from io import BytesIO
import html
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle



def _build_assessment_pdf(results):
    """Build a downloadable PDF report for the current ARAT v2.0 assessment."""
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
    story = [
        Paragraph("Argo Recovery Assessment Tool (ARAT)", styles["ARATv2Title"]),
        Paragraph("Assessment report — ARAT v2.0 Development", styles["ARATv2Small"]),
        Spacer(1, 4*mm),
    ]

    def add_table(title, rows):
        story.append(Paragraph(title, styles["ARATv2Section"]))
        data = [["Item", "Assessment result"]] + [
            [str(k), str(v if v is not None else "Not available")] for k, v in rows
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
        ("Current replacement cost", f"€{results.get('current_replacement_cost', 0):,.2f}"),
        ("Recovery date", results.get("recovery_date")),
        ("Recovery location", results.get("recovery_location")),
        ("Current technical status", results.get("technical_status")),
    ])
    add_table("Economic assessment", [
        ("Residual Technical Value (RTV)", f"€{results['residual_technical_value']:,.2f}"),
        ("Book Value", f"€{results['book_value']:,.2f}"),
        ("Applicable Tax Rate", f"{results['applicable_tax_rate']:.2f}%"),
        ("Estimated Import Charges", f"€{results['estimated_import_charges']:,.2f}"),
        ("Original Purchase Price", f"€{results.get('purchase_price', 0):,.2f}"),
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
    story.extend([
        Spacer(1, 4*mm),
        Paragraph(
            "This report summarises the information entered and indicators calculated "
            "during the current ARAT v2.0 session. Assessment data are not permanently "
            "stored or centrally shared by ARAT. Recovery and transport costs are outside "
            "the scope of this assessment.",
            styles["ARATv2Small"]
        )
    ])
    doc.build(story)
    output.seek(0)
    return output.getvalue()


st.set_page_config(page_title="ARAT v2.0 | Argo Recovery Assessment Tool", layout="wide")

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
h3 {font-weight:700 !important;font-size:1.18rem !important;}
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
[role="tooltip"],[data-testid="stTooltipContent"],[data-baseweb="tooltip"],
[role="tooltip"] *,[data-testid="stTooltipContent"] *,[data-baseweb="tooltip"] * {color:#FFFFFF !important;}
</style>
    """,
    unsafe_allow_html=True,
)

st.title("Argo Recovery Assessment Tool (ARAT)")
st.caption("Version 2.0 — Development")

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
COMMON_WEIGHTS = {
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
    recovery_date = st.session_state.get("a_recovery_date", date(2022, 7, 20))
    recovery_location = st.session_state.get("a_recovery_location", "North Atlantic Ocean")
    technical_status = st.session_state.get("a_status", "Operational with minor issues")
    purchase_price = float(st.session_state.get("a_purchase", 30000.0))
    age = float(st.session_state.get("a_age", 3.0))
    useful_life = float(st.session_state.get("a_life", 4.77))
    operational_capacity = int(st.session_state.get("a_capacity", 300))
    completed_cycles = int(st.session_state.get("a_cycles", 20))
    maximum_profile_depth = int(st.session_state.get("a_profile_depth", 2000))
    maximum_depth = int(st.session_state.get("a_max_depth", 2000))
    known_anomalies = st.session_state.get("a_anomalies", "None")
    documentation_score = int(st.session_state.get("score_documentation", 3))
    tax_rate = float(st.session_state.get("a_tax", 20.0))

    common_scores = {
        name: int(st.session_state.get(f"score_{name}", 3 if name in ["Hull / Pressure Case", "Telemetry & Electronics"] else 5))
        for name in COMMON_WEIGHTS
    }
    sensor_scores = {sensor: int(st.session_state.get(f"score_sensor_{sensor}", 5)) for sensor in selected}
    all_scores = {**common_scores, **sensor_scores}

    base_cost = float(st.session_state.get(f"base_{mission}", DEFAULT_BASE_COSTS[mission]))
    sensor_costs = {sensor: float(st.session_state.get(f"sensor_{sensor}", DEFAULT_SENSOR_COSTS[sensor])) for sensor in selected}
    replacement_cost = base_cost + sum(sensor_costs.values())
    common_block_share = base_cost / replacement_cost if replacement_cost else 0.0
    common_weight_sum = sum(COMMON_WEIGHTS.values())
    weights = {name: common_block_share * (weight / common_weight_sum) for name, weight in COMMON_WEIGHTS.items()}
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
        "float_id": float_id, "recovery_date": recovery_date, "recovery_location": recovery_location,
        "technical_status": technical_status, "mission_type": mission, "purchase_price": purchase_price,
        "age": age, "useful_life": useful_life, "operational_capacity": operational_capacity,
        "completed_cycles": completed_cycles, "maximum_profile_depth": maximum_profile_depth,
        "maximum_depth": maximum_depth, "known_anomalies": known_anomalies,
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
    c1,c2=st.columns(2)
    with c1:
        float_id=st.text_input("Float ID", "6901249", key="a_float_id")
        recovery_date=st.date_input("Recovery Date", date(2022,7,20), key="a_recovery_date")
        recovery_location=st.text_input("Recovery Location", "North Atlantic Ocean", key="a_recovery_location")
        technical_status=st.text_input("Current Technical Status", "Operational with minor issues", key="a_status")
    with c2:
        purchase_price=st.number_input("Purchase Price Back Then (€)",min_value=0.0,value=30000.0,step=100.0,key="a_purchase")
        age=st.number_input("Age (years)",min_value=0.0,value=3.0,step=0.1,key="a_age")
        useful_life=st.number_input("Estimated Useful Life (years)",min_value=0.1,value=4.77,step=0.1,key="a_life")
        operational_capacity=st.number_input("Expected Operational Capacity (cycles)",min_value=1,value=300,step=1,key="a_capacity")
    st.divider()
    st.header("Operational History")
    c1,c2,c3=st.columns(3)
    with c1: completed_cycles=st.number_input("Completed Cycles",min_value=0,value=20,step=1,key="a_cycles")
    with c2: maximum_profile_depth=st.number_input("Maximum Profile Depth (m)",min_value=0,value=2000,step=100,key="a_profile_depth")
    with c3: maximum_depth=st.number_input("Maximum Depth (m)",min_value=0,value=2000,step=100,key="a_max_depth")
    mission=st.selectbox("Platform / Mission Configuration",["Core","BGC","Deep"],index=1,key="a_mission")
    known_anomalies=st.text_area("Known Anomalies", "None",key="a_anomalies")
    st.subheader("Installed additional instrumentation")
    st.caption("CTD is included in every platform and is assessed separately below. Select only additional physical instruments actually installed.")
    allowed=list(DEFAULT_SENSOR_COSTS)
    if mission != "BGC":
        allowed=["Oxygen optode"]
    selected=st.multiselect("Additional instruments",allowed,default=[],key="a_sensors")
    dual="Combined dual module (Chlorophyll + Backscatter)"
    if dual in selected:
        selected=[x for x in selected if x not in ["Chlorophyll fluorescence sensor","Optical backscatter sensor"]]
        st.info("The combined dual module is counted as one physical instrument, one cost and one RFVI score.")
    st.divider()
    st.header("Subsystem Assessment")
    st.caption("Score each installed technical component from 0 (non-functional) to 5 (fully functional). Documentation & Traceability is recorded separately and does not contribute to RFVI.")
    common_scores={}
    labels=list(COMMON_WEIGHTS)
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
        manufacturer=st.selectbox("Manufacturer Support",["Full","Limited","None"],index=2,key="a_manufacturer")
        calibration=st.selectbox("Calibration Available",["Yes","Limited","No"],index=0,key="a_calibration")
    with c2:
        spares=st.selectbox("Spare Parts Availability",["Yes","Partial","No"],index=0,key="a_spares")
        repair=st.selectbox("Repair Feasibility",["High","Medium","Low"],index=1,key="a_repair")
    st.subheader("Customs & Import Assessment")
    tax_rate=st.number_input("Applicable Tax Rate (%)",min_value=0.0,max_value=100.0,value=20.0,step=0.5,key="a_tax")

    # RFVI v2.0: the common subsystem block retains v1.0 relative proportions.
    # Its total share is the platform base-cost share; installed additional instruments
    # receive cost-proportional shares of the complete replacement configuration.
    base_cost=float(st.session_state[f"base_{mission}"])
    sensor_costs={s:float(st.session_state[f"sensor_{s}"]) for s in selected}
    replacement_cost=base_cost+sum(sensor_costs.values())
    common_block_share=base_cost/replacement_cost if replacement_cost else 0.0
    common_weight_sum=sum(COMMON_WEIGHTS.values())
    weights={name:common_block_share*(w/common_weight_sum) for name,w in COMMON_WEIGHTS.items()}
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
    residual_value=purchase_price*residual_rate/100
    book_value=purchase_price*((residual_value/purchase_price)**(min(age,useful_life)/useful_life)) if purchase_price>0 and residual_value>0 else 0.0
    import_charges=book_value*tax_rate/100
    result={"float_id":float_id,"recovery_date":recovery_date,"recovery_location":recovery_location,"technical_status":technical_status,"mission_type":mission,"purchase_price":purchase_price,"age":age,"useful_life":useful_life,"operational_capacity":operational_capacity,"completed_cycles":completed_cycles,"maximum_profile_depth":maximum_profile_depth,"maximum_depth":maximum_depth,"known_anomalies":known_anomalies,"base_platform_cost":base_cost,"sensor_costs":sensor_costs,"installed_sensors":selected,"current_replacement_cost":replacement_cost,"subsystem_scores":all_scores,"documentation_score":documentation_score,"rfvi_weights_used":weights,"rfvi":rfvi,"ruf":ruf,"rff":rff,"recovery_pathway":pathway,"residual_technical_value":rtv,"residual_value_rate":residual_rate,"book_value":book_value,"applicable_tax_rate":tax_rate,"estimated_import_charges":import_charges,"manufacturer_support":manufacturer,"calibration_available":calibration,"spare_parts_available":spares,"repair_feasibility":repair,"rff_mappings_used":mapping}
    # Results are updated only when the user explicitly validates the current
    # Assessment. This avoids silently carrying forward an older snapshot.
    st.divider()
    st.subheader("Validate Assessment")
    st.caption(
        "After entering or changing assessment data, click the button below "
        "to calculate and save the results. Results will not be updated until "
        "the current inputs are validated."
    )
    if st.button("Validate Inputs & Update Results", type="primary", key="validate_assessment"):
        # Re-read the live widget state at the moment of validation rather than
        # relying on local variables assembled earlier in the page execution.
        validated_result = _calculate_current_assessment()
        st.session_state["arat_v2_results"] = validated_result.copy()
        st.session_state["arat_v2_results_validated"] = True
        st.session_state["arat_v2_validation_timestamp"] = date.today().isoformat()
        st.success("Assessment validated. Results have been updated.")

    # TEMPORARY DIAGNOSTICS: compare the live Assessment inputs with the
    # snapshot saved by the validation button. This section can be removed
    # once the state/update issue has been identified.
    st.divider()
    with st.expander("Temporary calculation diagnostics", expanded=True):
        saved = st.session_state.get("arat_v2_results")
        live_mission = st.session_state.get("a_mission", "Not available")
        st.write("**Current Assessment widget state**")
        d1, d2, d3 = st.columns(3)
        d1.metric("Selected configuration", str(live_mission))
        live_base = st.session_state.get(f"base_{live_mission}", DEFAULT_BASE_COSTS.get(live_mission, 0.0))
        d2.metric("Platform base cost", f"€{float(live_base):,.2f}")
        live_sensors = st.session_state.get("a_sensors", [])
        live_allowed = list(DEFAULT_SENSOR_COSTS) if live_mission == "BGC" else ["Oxygen optode"]
        live_sensors = [x for x in live_sensors if x in live_allowed]
        if "Combined dual module (Chlorophyll + Backscatter)" in live_sensors:
            live_sensors = [x for x in live_sensors if x not in ["Chlorophyll fluorescence sensor", "Optical backscatter sensor"]]
        live_replacement = float(live_base) + sum(float(st.session_state.get(f"sensor_{x}", DEFAULT_SENSOR_COSTS[x])) for x in live_sensors)
        d3.metric("Calculated replacement cost", f"€{live_replacement:,.2f}")
        live_residual = st.session_state.get(f"residual_{live_mission}", "Not available")
        st.write(f"**Residual value assumption for selected configuration:** {live_residual}%")
        st.write(f"**Installed additional instruments detected:** {', '.join(live_sensors) if live_sensors else 'None'}")
        st.divider()
        st.write("**Last validated snapshot (the values Results should display)**")
        if saved:
            s1, s2, s3 = st.columns(3)
            s1.metric("Saved configuration", str(saved.get("mission_type", "Not available")))
            s2.metric("Saved platform base cost", f"€{float(saved.get('base_platform_cost', 0)):,.2f}")
            s3.metric("Saved replacement cost", f"€{float(saved.get('current_replacement_cost', 0)):,.2f}")
            st.write(f"**Saved residual value assumption:** {saved.get('residual_value_rate', 'Not available')}%")
        else:
            st.info("No assessment has been validated in this session yet.")

elif page == "Results":
    # Results displays only the last explicitly validated assessment snapshot.
    # Assessment widget state is not read here because Streamlit may clean up
    # widget keys when those widgets are no longer rendered.
    r = st.session_state.get("arat_v2_results")
    st.header("Assessment Results")
    st.caption("Summary of the latest validated assessment from the Assessment section.")

    if not r:
        st.info("Complete the Assessment page first. Results will appear here.")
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
        with st.expander("Temporary calculation diagnostics"):
            st.write(f"Saved platform base cost: €{float(r.get('base_platform_cost', 0)):,.2f}")
            st.write(f"Saved residual value assumption: {r.get('residual_value_rate', 'Not available')}%")
            st.write(f"Validation date: {st.session_state.get('arat_v2_validation_timestamp', 'Not recorded')}")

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
        st.caption(
            f"Applicable tax rate: {r['applicable_tax_rate']:.2f}% · "
            f"Residual value assumption: {r['residual_value_rate']:.2f}% of original purchase price "
            f"(€{r['purchase_price']:,.2f})."
        )

        st.divider()
        st.subheader("Technical Assessment")
        tech1, tech2, tech3 = st.columns(3)
        tech1.metric("RFVI", f"{r['rfvi']:.2f}%")
        tech2.metric("RUF", f"{r['ruf']:.2f}%")
        tech3.metric("RFF", f"{r['rff']:.2f}%")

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
        ]
        import pandas as pd
        csv_data = pd.DataFrame(export_rows, columns=["Assessment item", "Result"]).to_csv(index=False)
        download_col1, download_col2 = st.columns(2)
        with download_col1:
            st.download_button(
                label="Download assessment data (CSV)",
                data=csv_data,
                file_name=f"ARAT_v2_{safe_float_id}_assessment.csv",
                mime="text/csv",
                use_container_width=True,
                type="primary",
            )
        with download_col2:
            st.download_button(
                label="Download assessment report (PDF)",
                data=_build_assessment_pdf(r),
                file_name=f"ARAT_v2_{safe_float_id}_assessment.pdf",
                mime="application/pdf",
                use_container_width=True,
                type="primary",
            )

elif page == "Methodology":
    st.header("Methodology")
    st.markdown(
        "This section presents the definitions and decision logic used in "
        "the ARAT v2.0 technical and economic assessment. It retains the "
        "explanatory structure of the original ARAT v1.0 methodology, with "
        "updates only where the assessment methodology has changed."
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
        "configuration. Additional instruments that are not installed are "
        "excluded. Each assessed component contributes according to its "
        "calculated weight, and the result is expressed on a 0–100 scale."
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
        "issues. The six common components retain the relative weighting "
        "proportions used in ARAT v1.0, scaled according to the platform base "
        "cost. Each installed additional instrument receives a weight "
        "proportional to its reference cost. All component weights are then "
        "normalised to sum to 100%. A combined dual module is treated as one "
        "physical instrument, with one score and one reference cost. "
        "Documentation & Traceability is assessed separately and does not "
        "contribute to the RFVI."
    )
    st.latex(r"RFVI=\frac{\sum_i(S_i\times W_i)}{5}\times100")
    st.write(
        "where Sᵢ is the score assigned to component i (on a 1–5 scale) and "
        "Wᵢ is its normalised weight (expressed as a fraction of 1)."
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
        "proportion of its replacement value. A lower RTV means that its "
        "condition, remaining use or refurbishment prospects reduce that "
        "estimated value. RTV is a technical valuation indicator, not a "
        "second-hand market price or a complete measure of recovery "
        "profitability. Transportation, mobilisation and other logistics "
        "costs are not included."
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
        "the recovered float. The pathway is determined through a simple "
        "decision rule based on the six common technical components and all "
        "additional physical instruments installed (excluding Documentation "
        "& Traceability), together with the feasibility of refurbishment."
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
        "**Refurbishment feasibility criteria:** refurbishment is considered "
        "feasible when the float cannot be directly redeployed but none of the "
        "critical refurbishment criteria indicates a critical constraint: "
        "manufacturer support must not be “None”, calibration must be available "
        "or limited, spare parts must be available or partially available, and "
        "repair feasibility must not be “Low”."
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
    st.subheader("9. Scope and Limitations")
    st.write(
        "ARAT focuses on the technical assessment and economic valuation of "
        "recovered Argo floats. It does not estimate transportation, shipping, "
        "mobilisation or other logistics-related costs, which are highly "
        "dependent on the recovery location, available transport infrastructure, "
        "operational arrangements and the circumstances of each recovery."
    )
    st.write(
        "These costs should therefore be assessed separately by the relevant "
        "recovery partners according to their specific operational context. "
        "ARAT is intended to complement, rather than replace, partner-specific "
        "logistical and cost assessments. Reference costs used to estimate "
        "replacement cost are indicative and may be adjusted by each partner."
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
    st.subheader("1. Residual Value at End of Estimated Useful Life")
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

st.markdown("<div style='margin-top:42px;padding-top:14px;border-top:1px solid #D8E2E9;color:#607789;font-size:12px;'>ARAT v2.0 — Development version · Recovery and transport costs are outside the scope of this tool.</div>",unsafe_allow_html=True)
