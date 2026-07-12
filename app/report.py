from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.units import inch
import io
from app.models import ExtractedInvoice, ValidationResult

def generate_report(invoice: ExtractedInvoice, validation: ValidationResult) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle('Title', fontSize=20, spaceAfter=20, 
                                  textColor=colors.HexColor('#1a1a2e'))
    elements.append(Paragraph("Invoice Analysis Report", title_style))
    elements.append(Spacer(1, 0.2 * inch))

    # Validation Status
    status_color = {
        "valid": colors.green,
        "warning": colors.orange,
        "invalid": colors.red
    }
    status_style = ParagraphStyle('Status', fontSize=14, 
                                   textColor=status_color[validation.is_valid])
    elements.append(Paragraph(f"Status: {validation.is_valid.upper()}", status_style))
    elements.append(Spacer(1, 0.2 * inch))

    # Invoice Details Table
    elements.append(Paragraph("Extracted Fields", styles['Heading2']))
    details_data = [
        ["Field", "Value"],
        ["Vendor Name", invoice.vendor_name or "Not found"],
        ["Invoice Number", invoice.invoice_number or "Not found"],
        ["Invoice Date", invoice.invoice_date or "Not found"],
        ["Due Date", invoice.due_date or "Not found"],
        ["Confidence Score", f"{(invoice.confidence_score or 0) * 100:.1f}%"],
    ]
    details_table = Table(details_data, colWidths=[2.5 * inch, 4 * inch])
    details_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(details_table)
    elements.append(Spacer(1, 0.3 * inch))

    # Line Items Table
    if invoice.line_items:
        elements.append(Paragraph("Line Items", styles['Heading2']))
        items_data = [["Description", "Qty", "Unit Price", "Amount"]]
        for item in invoice.line_items:
            items_data.append([
                item.description or "",
                str(item.quantity or ""),
                f"Rs.{item.unit_price:.2f}" if item.unit_price else "",
                f"Rs.{item.amount:.2f}"
            ])
        items_table = Table(items_data, colWidths=[3*inch, 1*inch, 1.5*inch, 1*inch])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(items_table)
        elements.append(Spacer(1, 0.3 * inch))

    # Financial Summary
    elements.append(Paragraph("Financial Summary", styles['Heading2']))
    summary_data = [
        ["Subtotal", f"Rs.{invoice.subtotal:.2f}" if invoice.subtotal else "Not found"],
        ["Tax", f"Rs.{invoice.tax:.2f}" if invoice.tax else "Not found"],
        ["Total", f"Rs.{invoice.total:.2f}" if invoice.total else "Not found"],
    ]
    if validation.corrected_total:
        summary_data.append(["Corrected Total", f"Rs.{validation.corrected_total:.2f}"])

    summary_table = Table(summary_data, colWidths=[2.5*inch, 4*inch])
    summary_table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 0.3 * inch))

    # Issues Section
    if validation.issues:
        elements.append(Paragraph("Issues Found", styles['Heading2']))
        for issue in validation.issues:
            elements.append(Paragraph(f"• {issue}", 
                          ParagraphStyle('Issue', textColor=colors.red, spaceAfter=5)))

    doc.build(elements)
    buffer.seek(0)
    return buffer.read()