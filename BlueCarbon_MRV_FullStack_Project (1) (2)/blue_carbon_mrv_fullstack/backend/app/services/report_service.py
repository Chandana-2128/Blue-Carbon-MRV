from pathlib import Path
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

OUT = Path(__file__).resolve().parents[2] / "data" / "mrv_report.pdf"

def build_report():
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(OUT), pagesize=A4)
    story = [
        Paragraph("AI-Assisted Blue Carbon MRV — Demo Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph(f"Generated: {datetime.utcnow().isoformat()} UTC", styles["Normal"]),
        Spacer(1, 12),
        Paragraph("Baseline: 2021 | Monitoring: 2025 | Main model: Random Forest | Final carbon calculation resolution: 30 m", styles["Normal"]),
        Spacer(1, 12),
        Paragraph("This prototype separates habitat classification, change detection, carbon calculation, uncertainty and field validation. Demo geometry and factors must be replaced with actual processed data for scientific use.", styles["Normal"]),
    ]
    doc.build(story)
    return OUT
