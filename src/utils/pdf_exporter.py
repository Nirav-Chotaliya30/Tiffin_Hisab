import os
from typing import Dict, Any, List
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas
from src.utils.helpers import format_date

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor("#64748B"))
        # Header accent bar
        self.setStrokeColor(colors.HexColor("#2563EB"))
        self.setLineWidth(1)
        self.line(40, A4[1] - 40, A4[0] - 40, A4[1] - 40)
        
        # Footer
        footer_text = f"Tiffin Hisab Desktop App  |  Page {self._pageNumber} of {page_count}"
        self.drawRightString(A4[0] - 40, 25, footer_text)
        self.drawString(40, 25, "Confidential - Local Expense Report")
        self.line(40, 40, A4[0] - 40, 40)
        self.restoreState()

class PDFExporter:

    @staticmethod
    def _create_styles():
        styles = getSampleStyleSheet()
        primary_color = colors.HexColor("#1E293B")
        accent_color = colors.HexColor("#2563EB")

        title_style = ParagraphStyle(
            'DocTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=22,
            leading=26,
            textColor=primary_color,
            spaceAfter=4
        )
        subtitle_style = ParagraphStyle(
            'DocSubtitle',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=11,
            leading=14,
            textColor=colors.HexColor("#64748B"),
            spaceAfter=15
        )
        section_style = ParagraphStyle(
            'SectionHeader',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=14,
            leading=18,
            textColor=accent_color,
            spaceBefore=12,
            spaceAfter=8
        )
        body_style = ParagraphStyle(
            'Body',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=10,
            leading=13,
            textColor=colors.HexColor("#334155")
        )
        bold_body = ParagraphStyle(
            'BoldBody',
            parent=body_style,
            fontName='Helvetica-Bold'
        )
        header_table_cell = ParagraphStyle(
            'HeaderCell',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=10,
            leading=12,
            textColor=colors.white,
            alignment=1
        )
        table_cell = ParagraphStyle(
            'TableCell',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9,
            leading=11,
            textColor=colors.HexColor("#1E293B")
        )
        table_cell_center = ParagraphStyle(
            'TableCellCenter',
            parent=table_cell,
            alignment=1
        )
        return {
            "title": title_style,
            "subtitle": subtitle_style,
            "section": section_style,
            "body": body_style,
            "bold": bold_body,
            "th": header_table_cell,
            "td": table_cell,
            "td_center": table_cell_center
        }

    @staticmethod
    def export_monthly_report_to_pdf(report: Dict[str, Any], file_path: str) -> bool:
        doc = SimpleDocTemplate(
            file_path,
            pagesize=A4,
            leftMargin=40,
            rightMargin=40,
            topMargin=50,
            bottomMargin=50
        )
        s = PDFExporter._create_styles()
        story = []

        # Title
        m_name = report.get("month_name", "")
        year = report.get("year", "")
        story.append(Paragraph(f"Tiffin Hisab - Monthly Expense Report", s["title"]))
        story.append(Paragraph(f"Statement Period: {m_name} {year}", s["subtitle"]))
        story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2563EB"), spaceAfter=15))

        # Metrics Table
        metrics_data = [
            [Paragraph("Total Expense", s["bold"]), Paragraph(f"₹{report['total_expense']:,.2f}", s["body"]),
             Paragraph("Total Tiffins", s["bold"]), Paragraph(str(report['total_tiffins']), s["body"])],
            [Paragraph("Food Expense", s["bold"]), Paragraph(f"₹{report['total_food']:,.2f}", s["body"]),
             Paragraph("Active Days", s["bold"]), Paragraph(str(report['entry_count']), s["body"])],
            [Paragraph("Chhas Expense", s["bold"]), Paragraph(f"₹{report['total_chhas']:,.2f}", s["body"]),
             Paragraph("Daily Avg Expense", s["bold"]), Paragraph(f"₹{report['avg_daily_expense']:,.2f}", s["body"])],
        ]
        metrics_table = Table(metrics_data, colWidths=[120, 130, 120, 140])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#CBD5E1")),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(metrics_table)
        story.append(Spacer(1, 20))

        # Breakdown Header
        story.append(Paragraph("Person-Wise Cost Distribution", s["section"]))

        # Table data
        table_data = [[
            Paragraph("Person Name", s["th"]),
            Paragraph("Days Attended", s["th"]),
            Paragraph("Food Share (₹)", s["th"]),
            Paragraph("Chhas Share (₹)", s["th"]),
            Paragraph("Total Share (₹)", s["th"])
        ]]

        for p in report.get("person_breakdown", []):
            table_data.append([
                Paragraph(p["person_name"], s["td"]),
                Paragraph(str(p["days_attended"]), s["td_center"]),
                Paragraph(f"{p['food_share']:,.2f}", s["td_center"]),
                Paragraph(f"{p['chhas_share']:,.2f}", s["td_center"]),
                Paragraph(f"{p['total_share']:,.2f}", s["td_center"]),
            ])

        # Summary Total Row
        table_data.append([
            Paragraph("Grand Total", s["th"]),
            Paragraph("-", s["th"]),
            Paragraph(f"{report['total_food']:,.2f}", s["th"]),
            Paragraph(f"{report['total_chhas']:,.2f}", s["th"]),
            Paragraph(f"{report['total_expense']:,.2f}", s["th"])
        ])

        breakdown_table = Table(table_data, colWidths=[150, 80, 95, 95, 95])
        t_style = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E293B")),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor("#2563EB")),
        ]
        # Alternating colors
        for i in range(1, len(table_data) - 1):
            if i % 2 == 0:
                t_style.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor("#F1F5F9")))

        breakdown_table.setStyle(TableStyle(t_style))
        story.append(breakdown_table)

        doc.build(story, canvasmaker=NumberedCanvas)
        return True

    @staticmethod
    def export_person_summary_to_pdf(summary: Dict[str, Any], file_path: str) -> bool:
        doc = SimpleDocTemplate(
            file_path,
            pagesize=A4,
            leftMargin=40,
            rightMargin=40,
            topMargin=50,
            bottomMargin=50
        )
        s = PDFExporter._create_styles()
        story = []

        p_name = summary.get("person_name", "Person")
        story.append(Paragraph(f"Tiffin Expense Summary - {p_name}", s["title"]))
        story.append(Paragraph(f"Individual Ledger Statement", s["subtitle"]))
        story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2563EB"), spaceAfter=15))

        # Financial Status Box
        metrics_data = [
            [Paragraph("Total Food Share", s["bold"]), Paragraph(f"₹{summary.get('total_food', 0):,.2f}", s["body"]),
             Paragraph("Total Paid", s["bold"]), Paragraph(f"₹{summary.get('total_paid', 0):,.2f}", s["body"])],
            [Paragraph("Total Chhas Share", s["bold"]), Paragraph(f"₹{summary.get('total_chhas', 0):,.2f}", s["body"]),
             Paragraph("Remaining Balance", s["bold"]), Paragraph(f"₹{summary.get('remaining_balance', 0):,.2f}", s["body"])],
            [Paragraph("Grand Total Owed", s["bold"]), Paragraph(f"₹{summary.get('grand_total', 0):,.2f}", s["body"]),
             Paragraph("Status", s["bold"]), Paragraph("Active" if summary.get("is_active") else "Disabled", s["body"])],
        ]
        metrics_table = Table(metrics_data, colWidths=[120, 130, 120, 140])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#CBD5E1")),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(metrics_table)
        story.append(Spacer(1, 20))

        # Participations Table
        story.append(Paragraph("Participation History", s["section"]))
        table_data = [[
            Paragraph("Date", s["th"]),
            Paragraph("Tiffins", s["th"]),
            Paragraph("Food Share (₹)", s["th"]),
            Paragraph("Chhas Share (₹)", s["th"]),
            Paragraph("Total (₹)", s["th"])
        ]]

        for p in summary.get("participations", []):
            table_data.append([
                Paragraph(format_date(p["date"]), s["td_center"]),
                Paragraph(str(p["num_tiffins"]), s["td_center"]),
                Paragraph(f"{p['food_share']:,.2f}", s["td_center"]),
                Paragraph(f"{p['chhas_share']:,.2f}", s["td_center"]),
                Paragraph(f"{p['total_share']:,.2f}", s["td_center"]),
            ])

        part_table = Table(table_data, colWidths=[100, 80, 110, 110, 115])
        t_style = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E293B")),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]
        for i in range(1, len(table_data)):
            if i % 2 == 0:
                t_style.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor("#F8FAFC")))

        part_table.setStyle(TableStyle(t_style))
        story.append(part_table)

        doc.build(story, canvasmaker=NumberedCanvas)
        return True

    @staticmethod
    def export_settlements_to_pdf(settlements: List[Dict[str, Any]], file_path: str) -> bool:
        doc = SimpleDocTemplate(
            file_path,
            pagesize=A4,
            leftMargin=40,
            rightMargin=40,
            topMargin=50,
            bottomMargin=50
        )
        s = PDFExporter._create_styles()
        story = []

        story.append(Paragraph("Tiffin Hisab - Settlement Summary", s["title"]))
        story.append(Paragraph("Overall Balances & Payment Status", s["subtitle"]))
        story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2563EB"), spaceAfter=15))

        table_data = [[
            Paragraph("Person", s["th"]),
            Paragraph("Participations", s["th"]),
            Paragraph("Total Owed (₹)", s["th"]),
            Paragraph("Amount Paid (₹)", s["th"]),
            Paragraph("Remaining (₹)", s["th"])
        ]]

        tot_owed_all = 0.0
        tot_paid_all = 0.0
        tot_rem_all = 0.0

        for st in settlements:
            tot_owed_all += st["total_owed"]
            tot_paid_all += st["total_paid"]
            tot_rem_all += st["remaining_balance"]
            table_data.append([
                Paragraph(st["person_name"], s["td"]),
                Paragraph(str(st["participation_count"]), s["td_center"]),
                Paragraph(f"{st['total_owed']:,.2f}", s["td_center"]),
                Paragraph(f"{st['total_paid']:,.2f}", s["td_center"]),
                Paragraph(f"{st['remaining_balance']:,.2f}", s["td_center"]),
            ])

        table_data.append([
            Paragraph("Grand Total", s["th"]),
            Paragraph("-", s["th"]),
            Paragraph(f"{tot_owed_all:,.2f}", s["th"]),
            Paragraph(f"{tot_paid_all:,.2f}", s["th"]),
            Paragraph(f"{tot_rem_all:,.2f}", s["th"])
        ])

        settle_table = Table(table_data, colWidths=[140, 85, 95, 95, 100])
        t_style = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E293B")),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor("#2563EB")),
        ]
        for i in range(1, len(table_data) - 1):
            if i % 2 == 0:
                t_style.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor("#F8FAFC")))

        settle_table.setStyle(TableStyle(t_style))
        story.append(settle_table)

        doc.build(story, canvasmaker=NumberedCanvas)
        return True
