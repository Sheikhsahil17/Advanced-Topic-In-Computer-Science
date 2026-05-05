"""Render the assessment report PDF from markdown-like source."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer

BASE_DIR = Path(__file__).resolve().parent.parent
SOURCE = BASE_DIR / "report_notes" / "report.md"
TARGET = BASE_DIR / "docs" / "Arcis_Fraud_Detection_Report.pdf"


def _styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="BodyJustified",
            parent=styles["BodyText"],
            fontName="Times-Roman",
            fontSize=11,
            leading=15,
            alignment=TA_JUSTIFY,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="TitleHuman",
            parent=styles["Title"],
            fontName="Times-Bold",
            fontSize=20,
            textColor=colors.HexColor("#1f2933"),
            spaceAfter=16,
        )
    )
    styles.add(
        ParagraphStyle(
            name="HeadingHuman",
            parent=styles["Heading2"],
            fontName="Times-Bold",
            fontSize=14,
            textColor=colors.HexColor("#243b53"),
            spaceBefore=12,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Reference",
            parent=styles["BodyText"],
            fontName="Times-Roman",
            fontSize=10.5,
            leading=14,
            spaceAfter=6,
        )
    )
    return styles


def build_pdf() -> Path:
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    styles = _styles()
    story = []

    for raw_line in SOURCE.read_text().splitlines():
        line = raw_line.strip()
        if not line:
            story.append(Spacer(1, 0.15 * cm))
            continue
        if line.startswith("# "):
            story.append(Paragraph(line[2:], styles["TitleHuman"]))
        elif line.startswith("## "):
            story.append(Paragraph(line[3:], styles["HeadingHuman"]))
        elif line.startswith("![") and "](" in line and line.endswith(")"):
            caption = line[2:].split("](", 1)[0]
            relative_path = line.split("](", 1)[1][:-1]
            image_path = BASE_DIR / relative_path
            story.append(Image(str(image_path), width=16.2 * cm, height=7.6 * cm))
            story.append(Paragraph(caption, styles["Reference"]))
        else:
            style = styles["Reference"] if line.startswith(("Baisholan", "European Union", "GDPR-Info", "Khan", "Lundberg", "Narasapuram", "Zafar")) else styles["BodyJustified"]
            story.append(Paragraph(line.replace("&", "&amp;"), style))

    doc = SimpleDocTemplate(
        str(TARGET),
        pagesize=A4,
        leftMargin=2.1 * cm,
        rightMargin=2.1 * cm,
        topMargin=2.0 * cm,
        bottomMargin=1.8 * cm,
        title="Explainable Real-Time Fraud Detection for Arcis Financial",
        author="basedbaba",
    )
    doc.build(story)
    return TARGET


if __name__ == "__main__":
    print(build_pdf())
