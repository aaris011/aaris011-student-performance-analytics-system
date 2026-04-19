"""
pdf_generator.py - PDF Report Card Generator
==============================================
Uses ReportLab to generate a styled PDF report card.
Install: pip install reportlab
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import io


# ── Color Palette ──────────────────────────────────────────────────────────────
DARK_BLUE  = colors.HexColor('#1e3a5f')
MID_BLUE   = colors.HexColor('#2563eb')
LIGHT_BLUE = colors.HexColor('#dbeafe')
GREEN      = colors.HexColor('#10b981')
RED        = colors.HexColor('#ef4444')
AMBER      = colors.HexColor('#f59e0b')
GRAY       = colors.HexColor('#6b7280')
LIGHT_GRAY = colors.HexColor('#f3f4f6')
WHITE      = colors.white
BLACK      = colors.black


def get_grade_color(grade):
    """Map grade letter to a ReportLab color."""
    return {
        'A+': GREEN,
        'A':  MID_BLUE,
        'B':  colors.HexColor('#6366f1'),
        'C':  AMBER,
        'D':  colors.HexColor('#f97316'),
        'F':  RED,
    }.get(grade, GRAY)


def generate_pdf_report(data: dict) -> io.BytesIO:
    """
    Build a styled PDF report card and return it as a BytesIO buffer.

    Args:
        data: Student report dict from app.py
    Returns:
        BytesIO buffer ready for Flask send_file()
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()
    story = []

    # ── Helper Styles ──────────────────────────────────────────────────────────
    title_style = ParagraphStyle('Title',
        fontSize=22, fontName='Helvetica-Bold',
        textColor=DARK_BLUE, alignment=TA_CENTER, spaceAfter=4
    )
    subtitle_style = ParagraphStyle('Subtitle',
        fontSize=11, fontName='Helvetica',
        textColor=GRAY, alignment=TA_CENTER, spaceAfter=12
    )
    section_style = ParagraphStyle('Section',
        fontSize=13, fontName='Helvetica-Bold',
        textColor=DARK_BLUE, spaceBefore=14, spaceAfter=6
    )
    body_style = ParagraphStyle('Body',
        fontSize=10, fontName='Helvetica',
        textColor=BLACK, spaceAfter=4
    )
    insight_style = ParagraphStyle('Insight',
        fontSize=10, fontName='Helvetica',
        textColor=colors.HexColor('#374151'),
        leftIndent=12, spaceAfter=3
    )

    # ── Header ─────────────────────────────────────────────────────────────────
    story.append(Paragraph("🎓 Student Performance Report Card", title_style))
    story.append(Paragraph(f"Generated on: {data.get('generated_at', '')}", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=DARK_BLUE))
    story.append(Spacer(1, 0.4*cm))

    # ── Student Info Table ─────────────────────────────────────────────────────
    story.append(Paragraph("Student Information", section_style))
    info_data = [
        ['Name', data['name'], 'Roll No.', data['roll_no']],
        ['Class', data['class_name'], 'Attendance', f"{data['attendance']}%"],
        ['Grade', data['grade'], 'Percentage', f"{data['percentage']}%"],
    ]
    info_table = Table(info_data, colWidths=[3.5*cm, 6*cm, 3.5*cm, 4*cm])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), LIGHT_BLUE),
        ('BACKGROUND', (2,0), (2,-1), LIGHT_BLUE),
        ('FONTNAME',   (0,0), (-1,-1), 'Helvetica'),
        ('FONTNAME',   (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME',   (2,0), (2,-1), 'Helvetica-Bold'),
        ('FONTSIZE',   (0,0), (-1,-1), 10),
        ('GRID',       (0,0), (-1,-1), 0.5, colors.HexColor('#d1d5db')),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [WHITE, LIGHT_GRAY]),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        # Highlight grade with color
        ('TEXTCOLOR', (1,2), (1,2), get_grade_color(data['grade'])),
        ('FONTNAME',  (1,2), (1,2), 'Helvetica-Bold'),
        ('FONTSIZE',  (1,2), (1,2), 13),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 0.4*cm))

    # ── Subject Marks Table ────────────────────────────────────────────────────
    story.append(Paragraph("Subject-wise Marks", section_style))
    subject_headers = ['#', 'Subject', 'Marks Obtained', 'Max Marks', 'Percentage', 'Status']
    subject_rows = [subject_headers]
    weak_list = [ws['subject'] for ws in data.get('weak_subjects', [])]

    for i, (subject, marks) in enumerate(data['subjects'].items(), 1):
        pct = marks  # marks are out of 100
        status = '✗ Fail' if subject in weak_list else '✓ Pass'
        subject_rows.append([
            str(i), subject, str(marks), '100', f"{pct}%", status
        ])

    # Add totals row
    subject_rows.append([
        '', 'TOTAL', str(data['total']), str(data['max_total']),
        f"{data['percentage']}%", data['grade']
    ])

    sub_table = Table(subject_rows, colWidths=[1*cm, 4.5*cm, 3.5*cm, 3*cm, 3*cm, 2.5*cm])
    sub_style = [
        # Header row
        ('BACKGROUND',  (0,0), (-1,0), DARK_BLUE),
        ('TEXTCOLOR',   (0,0), (-1,0), WHITE),
        ('FONTNAME',    (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',    (0,0), (-1,0), 10),
        ('ALIGN',       (0,0), (-1,-1), 'CENTER'),
        ('ALIGN',       (1,0), (1,-1), 'LEFT'),
        ('GRID',        (0,0), (-1,-1), 0.5, colors.HexColor('#d1d5db')),
        ('ROWBACKGROUNDS', (0,1), (-1,-2), [WHITE, LIGHT_GRAY]),
        ('TOPPADDING',  (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        # Totals row
        ('BACKGROUND',  (0,-1), (-1,-1), LIGHT_BLUE),
        ('FONTNAME',    (0,-1), (-1,-1), 'Helvetica-Bold'),
    ]
    # Red for failing subjects
    for i, (subject, marks) in enumerate(data['subjects'].items(), 1):
        if subject in weak_list:
            sub_style.append(('TEXTCOLOR', (5,i), (5,i), RED))
            sub_style.append(('FONTNAME', (5,i), (5,i), 'Helvetica-Bold'))
        else:
            sub_style.append(('TEXTCOLOR', (5,i), (5,i), GREEN))

    sub_table.setStyle(TableStyle(sub_style))
    story.append(sub_table)
    story.append(Spacer(1, 0.4*cm))

    # ── Performance Summary ────────────────────────────────────────────────────
    story.append(Paragraph("Performance Summary", section_style))
    trend = data.get('performance_trend', {})
    comparison = data.get('class_comparison', {})

    summary_data = [
        ['Metric', 'Value'],
        ['Class Average', f"{comparison.get('class_average', 'N/A')}%"],
        ['Student vs Class', comparison.get('position', 'N/A')],
        ['Performance Trend', trend.get('message', 'N/A')],
        ['Attendance Status', 'Good ✓' if data['attendance'] >= 75 else 'Low ⚠️'],
    ]
    summary_table = Table(summary_data, colWidths=[8*cm, 9*cm])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), DARK_BLUE),
        ('TEXTCOLOR',  (0,0), (-1,0), WHITE),
        ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTNAME',   (0,1), (0,-1), 'Helvetica-Bold'),
        ('BACKGROUND', (0,1), (0,-1), LIGHT_BLUE),
        ('FONTSIZE',   (0,0), (-1,-1), 10),
        ('GRID',       (0,0), (-1,-1), 0.5, colors.HexColor('#d1d5db')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LIGHT_GRAY]),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(summary_table)

    # ── Insights ───────────────────────────────────────────────────────────────
    insights = data.get('insights', [])
    if insights:
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph("Teacher's Insights", section_style))
        for insight in insights:
            story.append(Paragraph(f"• {insight}", insight_style))

    # ── Weak Subjects Warning ──────────────────────────────────────────────────
    weak = data.get('weak_subjects', [])
    if weak:
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph("⚠️ Subjects Requiring Attention", section_style))
        for ws in weak:
            story.append(Paragraph(
                f"• <b>{ws['subject']}</b>: Scored {ws['marks']}/100 — {ws['message']}",
                insight_style
            ))

    # ── Footer ─────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.5*cm))
    story.append(HRFlowable(width="100%", thickness=1, color=GRAY))
    footer_style = ParagraphStyle('Footer',
        fontSize=8, fontName='Helvetica', textColor=GRAY, alignment=TA_CENTER
    )
    story.append(Paragraph(
        "This report was generated automatically by the Student Performance Analysis System.",
        footer_style
    ))

    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer
