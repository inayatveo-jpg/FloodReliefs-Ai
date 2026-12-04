from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
import json

def export_pdf(state, path):
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm)
    story = [Paragraph("FloodRelief AI — Operational State Report", styles["Title"]), Spacer(1, 8)]
    story.append(Paragraph("This report reflects the currently saved operational state. Unknown values are not inferred.", styles["BodyText"]))
    story.append(Spacer(1, 10))
    story.append(Preformatted(json.dumps(state, ensure_ascii=False, indent=2, default=str), styles["Code"]))
    doc.build(story)
