"""
DOCX Report Generator
Produces professional clinical guidance DOCX reports
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import datetime
import io


CATEGORY_COLORS = {
    "Good":         RGBColor(0x00, 0xc8, 0x53),
    "Satisfactory": RGBColor(0xF9, 0xA8, 0x25),
    "Moderate":     RGBColor(0xFF, 0x6F, 0x00),
    "Poor":         RGBColor(0xD3, 0x2F, 0x2F),
    "Very Poor":    RGBColor(0x6A, 0x1B, 0x9A),
    "Severe":       RGBColor(0x4E, 0x00, 0x20),
    "No Data":      RGBColor(0x75, 0x75, 0x75),
}


def set_cell_bg(cell, hex_color: str):
    """Set table cell background color."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)


def add_heading(doc, text, level=1, color=None, center=False):
    p = doc.add_paragraph()
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt([22, 16, 13, 11][min(level, 3)])
    if color:
        run.font.color.rgb = color
    return p


def add_colored_badge(doc, category: str):
    """Add AQI category badge paragraph."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"  AQI Category: {category}  ")
    run.bold = True
    run.font.size = Pt(14)
    color = CATEGORY_COLORS.get(category, RGBColor(0x75, 0x75, 0x75))
    run.font.color.rgb = color


def generate_docx_report(
    city: str,
    state: str,
    aqi: float,
    category: str,
    advisory_text: str,
    clinical_text: str,
    station_name: str = "",
    total_stations: int = 0,
    valid_stations: int = 0,
) -> bytes:
    """Generate and return a DOCX clinical guidance report as bytes."""

    doc = Document()

    # ── Page margins ────────────────────────────────────────────────────────
    section = doc.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    # ── Header ──────────────────────────────────────────────────────────────
    header = doc.sections[0].header
    header_para = header.paragraphs[0]
    header_para.text = "CLINICAL AIR QUALITY GUIDANCE REPORT  |  AQI Health Impact Generator"
    header_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in header_para.runs:
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    # ── Title block ─────────────────────────────────────────────────────────
    add_heading(doc, "Air Quality Health Impact Report Generator", level=0,
                color=RGBColor(0x1A, 0x23, 0x7E), center=True)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sr = sub.add_run(
        "Converting AQI data into personalized health advisories for vulnerable populations."
    )
    sr.font.size = Pt(10)
    sr.font.color.rgb = RGBColor(0x61, 0x61, 0x61)
    sr.italic = True

    loc = doc.add_paragraph()
    loc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    lr = loc.add_run(f"Location: {city}, {state}")
    lr.font.size = Pt(12)
    lr.font.color.rgb = RGBColor(0x42, 0x42, 0x42)

    doc.add_paragraph()

    # ── AQI Summary Table ────────────────────────────────────────────────────
    add_heading(doc, "1. Air Quality Status", level=1, color=RGBColor(0x1A, 0x23, 0x7E))

    table = doc.add_table(rows=2, cols=4)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    headers = ["Location", "AQI Value", "Category", "Report Date"]
    values = [
        station_name or f"{city}, {state}",
        str(int(aqi)),
        category,
        datetime.datetime.now().strftime("%d %b %Y, %H:%M IST"),
    ]
    cat_hex = {
        "Good": "00c853", "Satisfactory": "F9A825", "Moderate": "FF6F00",
        "Poor": "D32F2F", "Very Poor": "6A1B9A", "Severe": "4E0020",
    }.get(category, "757575")

    for i, (h, v) in enumerate(zip(headers, values)):
        hcell = table.cell(0, i)
        hcell.text = h
        hcell.paragraphs[0].runs[0].bold = True
        hcell.paragraphs[0].runs[0].font.size = Pt(10)
        set_cell_bg(hcell, "1A237E")
        hcell.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

        vcell = table.cell(1, i)
        vcell.text = v
        vcell.paragraphs[0].runs[0].font.size = Pt(11)
        if i == 2:
            vcell.paragraphs[0].runs[0].bold = True
            set_cell_bg(vcell, cat_hex)
            vcell.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    doc.add_paragraph()

    # ── Data Coverage ────────────────────────────────────────────────────────
    coverage = doc.add_paragraph()
    cr = coverage.add_run(
        f"📊 Data Coverage: {valid_stations} of {total_stations} CPCB monitoring stations "
        f"reporting valid AQI data  |  Source: CPCB Real-Time AQI System"
    )
    cr.font.size = Pt(9)
    cr.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    cr.italic = True

    doc.add_paragraph()

    # ── Health Advisories ────────────────────────────────────────────────────
    add_heading(doc, "2. Vulnerability-Specific Health Advisories", level=1,
                color=RGBColor(0x1A, 0x23, 0x7E))

    if advisory_text and "⚠️" not in advisory_text[:30]:
        doc.add_paragraph(advisory_text)
    else:
        # Fallback structured advisories
        from utils.data_processor import HEALTH_IMPACT
        impact = HEALTH_IMPACT.get(category, HEALTH_IMPACT["Good"])

        groups = [
            ("👶 Children (0–14 years)", impact["children"]),
            ("👴 Elderly (60+ years)", impact["elderly"]),
            ("🫁 Asthma / Respiratory Patients", impact["asthma"]),
            ("🏥 Clinical Guidance", impact["clinical"]),
            ("🛡️ General Public", impact["general"]),
        ]

        for title, content in groups:
            add_heading(doc, title, level=2, color=RGBColor(0x37, 0x47, 0x4F))
            p = doc.add_paragraph(content)
            p.paragraph_format.left_indent = Cm(0.5)
            p.runs[0].font.size = Pt(11)

    doc.add_paragraph()

    # ── Clinical Report ──────────────────────────────────────────────────────
    add_heading(doc, "3. Clinical Guidance Note for Healthcare Providers", level=1,
                color=RGBColor(0x1A, 0x23, 0x7E))

    if clinical_text and "failed" not in clinical_text[:20]:
        doc.add_paragraph(clinical_text)
    else:
        from utils.data_processor import HEALTH_IMPACT
        impact = HEALTH_IMPACT.get(category, HEALTH_IMPACT["Good"])
        doc.add_paragraph(impact["clinical"])

    doc.add_paragraph()

    # ── WHO Reference Table ─────────────────────────────────────────────────
    add_heading(doc, "4. WHO Air Quality Guideline Reference", level=1,
                color=RGBColor(0x1A, 0x23, 0x7E))

    who_table = doc.add_table(rows=5, cols=3)
    who_table.style = 'Table Grid'
    who_headers = ["Pollutant", "WHO 2021 Guideline", "Health Significance"]
    who_rows = [
        ["PM2.5 (24-hr avg)", "15 µg/m³", "Penetrates deep lung tissue; cardiovascular & respiratory risk"],
        ["PM10 (24-hr avg)", "45 µg/m³", "Irritates airways; aggravates asthma and bronchitis"],
        ["NO₂ (24-hr avg)", "25 µg/m³", "Lung inflammation; increased respiratory infections"],
        ["O₃ (8-hr avg)", "100 µg/m³", "Triggers asthma attacks; reduces lung function"],
    ]

    for j, h in enumerate(who_headers):
        cell = who_table.cell(0, j)
        cell.text = h
        cell.paragraphs[0].runs[0].bold = True
        cell.paragraphs[0].runs[0].font.size = Pt(10)
        set_cell_bg(cell, "1A237E")
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, row in enumerate(who_rows):
        for j, val in enumerate(row):
            cell = who_table.cell(i + 1, j)
            cell.text = val
            cell.paragraphs[0].runs[0].font.size = Pt(10)
            if i % 2 == 0:
                set_cell_bg(cell, "E8EAF6")

    doc.add_paragraph()

    # ── AQI Scale Reference ─────────────────────────────────────────────────
    add_heading(doc, "5. CPCB AQI Scale Reference", level=1,
                color=RGBColor(0x1A, 0x23, 0x7E))

    aqi_table = doc.add_table(rows=7, cols=3)
    aqi_table.style = 'Table Grid'
    aqi_headers = ["AQI Range", "Category", "Health Impact"]
    aqi_rows = [
        ["0–50",    "Good",         "Minimal health impact"],
        ["51–100",  "Satisfactory", "Minor breathing discomfort for sensitive people"],
        ["101–200", "Moderate",     "Breathing discomfort for people with lung disease"],
        ["201–300", "Poor",         "Breathing discomfort for most people on prolonged exposure"],
        ["301–400", "Very Poor",    "Respiratory illness on prolonged exposure"],
        ["401+",    "Severe",       "Affects healthy people; serious impact on sensitive groups"],
    ]
    aqi_colors = ["00c853", "F9A825", "FF6F00", "D32F2F", "6A1B9A", "4E0020"]

    for j, h in enumerate(aqi_headers):
        cell = aqi_table.cell(0, j)
        cell.text = h
        cell.paragraphs[0].runs[0].bold = True
        cell.paragraphs[0].runs[0].font.size = Pt(10)
        set_cell_bg(cell, "1A237E")
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, (row, color) in enumerate(zip(aqi_rows, aqi_colors)):
        for j, val in enumerate(row):
            cell = aqi_table.cell(i + 1, j)
            cell.text = val
            cell.paragraphs[0].runs[0].font.size = Pt(10)
            if j == 1:
                cell.paragraphs[0].runs[0].bold = True
                set_cell_bg(cell, color)
                cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    doc.add_paragraph()

    # ── Footer note ─────────────────────────────────────────────────────────
    footer_para = doc.add_paragraph()
    footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = footer_para.add_run(
        "This report is auto-generated by the AQI Health Impact Generator using CPCB real-time data. "
        "For emergencies, call 112 or the nearest district hospital."
    )
    fr.font.size = Pt(9)
    fr.italic = True
    fr.font.color.rgb = RGBColor(0x75, 0x75, 0x75)

    # ── Save to bytes ────────────────────────────────────────────────────────
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()
