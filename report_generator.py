
import csv
import io
import html

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


# =====================================
# 1. GENERATE PDF REPORT
# =====================================

def generate_pdf_report(candidate_results, job_title):

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#4B0082"),
        fontSize=20
    )

    heading_style = ParagraphStyle(
        "CandidateHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#4B0082")
    )

    content = []

    # Report heading
    content.append(
        Paragraph("AI Resume Screening Report", title_style)
    )

    content.append(Spacer(1, 15))

    content.append(
        Paragraph(
            f"<b>Job Position:</b> {html.escape(str(job_title))}",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"<b>Total Candidates:</b> {len(candidate_results)}",
            styles["Normal"]
        )
    )

    content.append(Spacer(1, 20))

    # Candidate details
    for rank, candidate in enumerate(candidate_results, start=1):

        content.append(
            Paragraph(
                f"Rank #{rank} - {html.escape(str(candidate['Name']))}",
                heading_style
            )
        )

        content.append(Spacer(1, 8))


        # Table text styles
        cell_style = ParagraphStyle(
            "CellStyle",
            parent=styles["Normal"],
            fontSize=9,
            leading=13,
            wordWrap="CJK"
        )

        header_style = ParagraphStyle(
            "HeaderStyle",
            parent=cell_style,
            textColor=colors.white
        )

        # Candidate information
        raw_data = [
            ["Candidate Information", "Details"],
            ["Email", candidate["Email"]],
            ["Skills", candidate["Skills"]],
            ["Matched Skills", candidate["Matched Skills"]],
            ["Skills Score", f"{candidate['Skills Score']}%"],
            ["Education Score", f"{candidate['Education Score']}%"],
            ["Experience Score", f"{candidate['Experience Score']}%"],
            ["Similarity Score", f"{candidate['Similarity Score']}%"],
            ["Final Score", f"{candidate['Final Score']}%"],
            ["Classification", candidate["Classification"]]
        ]

        # Convert text into wrapping Paragraph objects
        data = []

        for row_index, row in enumerate(raw_data):

            if row_index == 0:
                data.append([
                    Paragraph(html.escape(str(value)), header_style)
                    for value in row
                ])
            else:
                data.append([
                    Paragraph(html.escape(str(value)), cell_style)
                    for value in row
                ])

        table = Table(
            data,
            colWidths=[2 * inch, 4 * inch],
            repeatRows=1
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#4B0082")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BACKGROUND", (0, 1), (-1, -1),
             colors.HexColor("#F5F3FA"))
        ]))


        table = Table(
            data,
            colWidths=[2 * inch, 4 * inch]
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#4B0082")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 7),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BACKGROUND", (0, 1), (-1, -1),
             colors.HexColor("#F5F3FA"))
        ]))

        content.append(table)
        content.append(Spacer(1, 25))

    content.append(Spacer(1, 10))

    content.append(
        Paragraph(
            "Note: Scores are automated screening indicators "
            "based on the configured job criteria. They should "
            "not replace human review.",
            styles["Italic"]
        )
    )

    document.build(content)

    buffer.seek(0)

    return buffer.getvalue()


# =====================================
# 2. GENERATE CSV REPORT
# =====================================

def generate_csv_report(candidate_results):

    output = io.StringIO()

    fieldnames = [
        "Rank",
        "Name",
        "Email",
        "Skills",
        "Matched Skills",
        "Skills Score",
        "Education Score",
        "Experience Score",
        "Similarity Score",
        "Final Score",
        "Classification"
    ]

    writer = csv.DictWriter(
        output,
        fieldnames=fieldnames
    )

    writer.writeheader()

    for rank, candidate in enumerate(candidate_results, start=1):

        writer.writerow({
            "Rank": rank,
            "Name": candidate["Name"],
            "Email": candidate["Email"],
            "Skills": candidate["Skills"],
            "Matched Skills": candidate["Matched Skills"],
            "Skills Score": candidate["Skills Score"],
            "Education Score": candidate["Education Score"],
            "Experience Score": candidate["Experience Score"],
            "Similarity Score": candidate["Similarity Score"],
            "Final Score": candidate["Final Score"],
            "Classification": candidate["Classification"]
        })

    return output.getvalue().encode("utf-8-sig")
