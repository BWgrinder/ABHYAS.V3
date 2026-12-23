
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


def make_pdf(result):
    """Generate a downloadable ABHYAS Top 10 PDF report."""

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ABHYASTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=24,
        textColor=colors.HexColor("#18345B"),
        alignment=TA_CENTER,
        spaceAfter=5,
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#52749D"),
        alignment=TA_CENTER,
        spaceAfter=18,
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#18345B"),
        spaceBefore=12,
        spaceAfter=8,
    )

    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=9,
        leading=13,
    )

    story = []

    meta = result.get("meta", {})

    story.append(Paragraph("ABHYAS", title_style))
    story.append(
        Paragraph("YOUR EXAMS. DECODED.", subtitle_style)
    )

    story.append(
        Paragraph("Your Top 10 Revision Priorities", heading_style)
    )

    details = [
        ["Board", meta.get("board", "Not specified")],
        ["Class", meta.get("grade", "Not specified")],
        ["Subject", meta.get("subject", "Not specified")],
        ["Exam", meta.get("exam_type", "Not specified")],
        ["Exam date", meta.get("exam_date", "Not specified")],
    ]

    details_table = Table(details, colWidths=[35 * mm, 135 * mm])

    details_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8F0FA")),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#18345B")),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D5DFEA")),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(details_table)
    story.append(Spacer(1, 14))

    story.append(
        Paragraph("Ranked Topic List", heading_style)
    )

    rows = [
        ["Rank", "Topic", "Priority", "Supporting evidence"]
    ]

    for item in result.get("topics", [])[:10]:
        evidence = ", ".join(item.get("evidence", []))
        if not evidence:
            evidence = "No document evidence"

        rows.append([
            str(item.get("rank", "")),
            Paragraph(str(item.get("topic", "")), body_style),
            f"{item.get('priority', 0)}%",
            Paragraph(evidence, body_style),
        ])

    table = Table(
        rows,
        colWidths=[15 * mm, 65 * mm, 22 * mm, 68 * mm],
        repeatRows=1,
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#18345B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D5DFEA")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F1F5FA"),
        ]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("ALIGN", (2, 0), (2, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(table)
    story.append(Spacer(1, 15))

    story.append(
        Paragraph("Important Information", heading_style)
    )

    limitations = result.get(
        "limitations",
        "This ranking is a revision-planning indicator, not an exam prediction."
    )

    story.append(Paragraph(str(limitations), body_style))

    story.append(Spacer(1, 12))

    story.append(
        Paragraph(
            "ABHYAS | Study strategically. Revise confidently.",
            subtitle_style,
        )
    )

    doc.build(story)

    buffer.seek(0)
    return buffer.getvalue()
