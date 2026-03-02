from datetime import datetime
from io import BytesIO
from typing import Dict

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def generate_pdf(report_data: Dict[str, object], output_path: str) -> bytes:
    """Generate a professional PDF report and return its bytes."""
    try:
        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        c.setFillColor(colors.HexColor("#111827"))
        c.rect(0, 0, width, height, fill=1, stroke=0)

        c.setFillColor(colors.HexColor("#F9FAFB"))
        c.setFont("Helvetica-Bold", 20)
        c.drawString(40, height - 50, "BugScribe AI")

        c.setFont("Helvetica", 12)
        c.setFillColor(colors.HexColor("#93C5FD"))
        cvss_text = f"CVSS: {report_data.get('cvss_score', 'N/A')} ({report_data.get('cvss_vector', '')})"
        c.drawString(40, height - 75, cvss_text)

        y = height - 120
        section_color = colors.HexColor("#60A5FA")
        text_color = colors.HexColor("#E5E7EB")

        def draw_section(title: str, content: str) -> int:
            """Draw a titled section on the PDF."""
            nonlocal y
            try:
                c.setFillColor(section_color)
                c.setFont("Helvetica-Bold", 12)
                c.drawString(40, y, title)
                y -= 16
                c.setFillColor(text_color)
                c.setFont("Helvetica", 10)
                for line in content.splitlines():
                    if y < 60:
                        c.showPage()
                        c.setFillColor(colors.HexColor("#111827"))
                        c.rect(0, 0, width, height, fill=1, stroke=0)
                        c.setFillColor(text_color)
                        y = height - 60
                    c.drawString(40, y, line[:120])
                    y -= 14
                y -= 8
                return y
            except Exception:
                return y

        draw_section("Title", str(report_data.get("title", "")))
        draw_section("Severity", str(report_data.get("severity", "")))
        draw_section("Summary", str(report_data.get("summary", "")))
        draw_section("Steps to Reproduce", str(report_data.get("steps", "")))
        draw_section("Proof of Concept", str(report_data.get("poc", "")))
        draw_section("Impact", str(report_data.get("impact", "")))
        draw_section("Affected Component", str(report_data.get("component", "")))
        draw_section("Remediation", str(report_data.get("remediation", "")))
        draw_section("References", str(report_data.get("references", "")))

        c.setFillColor(colors.HexColor("#9CA3AF"))
        c.setFont("Helvetica", 8)
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
        report_id = str(report_data.get("report_id", "N/A"))
        c.drawString(40, 30, f"Generated {timestamp} | Report ID {report_id}")

        c.save()
        pdf_bytes = buffer.getvalue()
        buffer.close()
        return pdf_bytes
    except Exception:
        return b""
