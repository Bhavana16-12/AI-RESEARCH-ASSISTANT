
from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
    PageBreak
)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from xml.sax.saxutils import escape


def generate_pdf(question, report, sources):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=23,
        textColor=colors.HexColor("#3730A3"),
        alignment=TA_CENTER,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#3730A3"),
        spaceBefore=14,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        fontSize=10,
        leading=16,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=9
    )

    story = []

    story.append(Paragraph("AI RESEARCH ASSISTANT", title_style))

    story.append(Paragraph(
        "AI-Powered Research Report",
        ParagraphStyle(
            "Subtitle",
            parent=body_style,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#64748B")
        )
    ))

    story.append(Spacer(1, 15))

    story.append(HRFlowable(
        width="100%",
        color=colors.HexColor("#818CF8"),
        thickness=2
    ))

    story.append(Spacer(1, 15))

    story.append(Paragraph("Research Question", heading_style))

    story.append(Paragraph(
        escape(question),
        body_style
    ))

    story.append(Paragraph(
        "Generated on: " + datetime.now().strftime("%d-%m-%Y %H:%M"),
        body_style
    ))

    story.append(Spacer(1, 15))

    story.append(Paragraph("Research Findings", heading_style))

    # Convert basic Markdown into readable PDF paragraphs
    for line in report.splitlines():

        line = line.strip()

        if not line:
            story.append(Spacer(1, 5))
            continue

        if line.startswith("### "):
            story.append(Paragraph(
                escape(line[4:]),
                heading_style
            ))

        elif line.startswith("## "):
            story.append(Paragraph(
                escape(line[3:]),
                heading_style
            ))

        elif line.startswith("# "):
            story.append(Paragraph(
                escape(line[2:]),
                heading_style
            ))

        elif line.startswith("- ") or line.startswith("* "):
            story.append(Paragraph(
                "• " + escape(line[2:]),
                body_style
            ))

        else:
            story.append(Paragraph(
                escape(line),
                body_style
            ))

    story.append(Spacer(1, 15))

    story.append(HRFlowable(
        width="100%",
        color=colors.HexColor("#CBD5E1"),
        thickness=1
    ))

    story.append(Paragraph("Original Research Sources", heading_style))

    for index, source in enumerate(sources, 1):

        title = escape(str(source.get("title", "Source")))
        url = str(source.get("url", ""))

        story.append(Paragraph(
            f"<b>[{index}] {title}</b>",
            body_style
        ))

        if url.startswith(("https://", "http://")):
            safe_url = escape(url, {'"': "&quot;"})

            story.append(Paragraph(
                f'<link href="{safe_url}" color="#2563EB">'
                f'{escape(url)}</link>',
                body_style
            ))

    def add_page_number(canvas, doc):
        canvas.saveState()

        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.HexColor("#64748B"))

        canvas.drawCentredString(
            A4[0] / 2,
            1 * cm,
            f"AI Research Assistant | Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    buffer.seek(0)

    return buffer.getvalue()
