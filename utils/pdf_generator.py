# FILE: utils/pdf_generator.py
# AUTO-FIXED PDF GENERATOR (CSV + EXCEL + PDF)

import os
import sqlite3
import pandas as pd
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


class PDFReportGenerator:
    def __init__(self):
        self.report_dir = "reports"
        self.db_path = "smart_agriculture.db"

        if not os.path.exists(self.report_dir):
            os.makedirs(self.report_dir)

    def get_db(self):
        return sqlite3.connect(self.db_path)

    # =====================================================
    # INVOICE PDF (THIS IS WHAT YOU NEED)
    # =====================================================
    def generate_invoice_pdf(self, invoice_data: dict):

        filename = f"{invoice_data['invoice_no']}.pdf"
        filepath = os.path.join(self.report_dir, filename)

        doc = SimpleDocTemplate(filepath, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = []

        # HEADER
        elements.append(Paragraph(
            invoice_data.get("company_name", "Smart Agriculture Management System"),
            styles["Title"]
        ))
        elements.append(Paragraph("INVOICE", styles["Heading2"]))
        elements.append(Spacer(1, 10))

        elements.append(Paragraph(f"Invoice No: {invoice_data['invoice_no']}", styles["Normal"]))
        elements.append(Paragraph(f"Invoice Date: {invoice_data['invoice_date']}", styles["Normal"]))
        elements.append(Paragraph(f"Due Date: {invoice_data['due_date']}", styles["Normal"]))
        elements.append(Paragraph(f"Customer: {invoice_data['customer']}", styles["Normal"]))

        elements.append(Spacer(1, 15))

        # ITEMS TABLE
        table_data = [["Item", "Qty", "Unit", "Rate (₹)", "Amount (₹)"]]

        for item in invoice_data["items"]:
            table_data.append([
                item["description"],
                str(item["quantity"]),
                item["unit"],
                f"{item['rate']:.2f}",
                f"{item['amount']:.2f}"
            ])

        table = Table(table_data, colWidths=[160, 50, 50, 80, 80])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.green),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("ALIGN", (1, 1), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")
        ]))

        elements.append(table)
        elements.append(Spacer(1, 15))

        # TOTALS
        totals = [
            ["Subtotal", f"₹{invoice_data['subtotal']:.2f}"],
            ["Tax", f"₹{invoice_data['tax']:.2f}"],
            ["Shipping", f"₹{invoice_data['shipping']:.2f}"],
            ["Discount", f"-₹{invoice_data['discount']:.2f}"],
            ["Grand Total", f"₹{invoice_data['grand_total']:.2f}"]
        ]

        total_table = Table(totals, colWidths=[200, 120])
        total_table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("FONTNAME", (-1, -1), (-1, -1), "Helvetica-Bold")
        ]))

        elements.append(total_table)
        elements.append(Spacer(1, 10))

        if invoice_data.get("notes"):
            elements.append(Paragraph("<b>Notes:</b>", styles["Heading4"]))
            elements.append(Paragraph(invoice_data["notes"], styles["Normal"]))

        doc.build(elements)
        return filepath
