"""
Additional Export Functions - Append to utils_export.py
"""

def generate_application_pdf(application, customer, inspection=None):
    """Generate application details PDF"""
    from io import BytesIO
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from datetime import datetime
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1976D2'),
        spaceAfter=30,
        alignment=1
    )
    
    elements.append(Paragraph("WEB BONAIRE N.V.", title_style))
    elements.append(Paragraph("APPLICATION DETAILS", styles['Heading2']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Application Info
    data = [
        ['Application Number:', application.application_number],
        ['Customer ID:', customer.customer_id],
        ['Customer Name:', customer.full_name],
        ['Service Type:', application.service_type],
        ['Connection Size:', application.connection_size],
        ['Service Address:', application.service_address],
        ['Status:', application.status],
        ['Applied Date:', application.created_at.strftime('%Y-%m-%d') if application.created_at else 'N/A']
    ]
    
    if inspection:
        data.extend([
            ['', ''],
            ['Inspection Status:', 'Completed'],
            ['Zone Classification:', inspection.zone_classification],
            ['Inspection Date:', inspection.inspection_date.strftime('%Y-%m-%d') if inspection.inspection_date else 'N/A']
        ])
    
    table = Table(data, colWidths=[2.5*inch, 4*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E3F2FD')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(table)
    elements.append(Spacer(1, 0.5*inch))
    elements.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer


def generate_customers_excel(customers):
    """Generate Excel file with all customers"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    from io import BytesIO
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Customers"
    
    # Headers
    headers = ['Customer ID', 'Full Name', 'ID Number', 'Phone', 'Email', 'Type', 'Created Date']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col)
        cell.value = header
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="1976D2", end_color="1976D2", fill_type="solid")
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Data
    for row, customer in enumerate(customers, 2):
        ws.cell(row=row, column=1, value=customer.customer_id)
        ws.cell(row=row, column=2, value=customer.full_name)
        ws.cell(row=row, column=3, value=customer.id_number)
        ws.cell(row=row, column=4, value=customer.contact_phone)
        ws.cell(row=row, column=5, value=customer.contact_email)
        ws.cell(row=row, column=6, value=customer.customer_type)
        ws.cell(row=row, column=7, value=customer.created_at.strftime('%Y-%m-%d') if customer.created_at else 'N/A')
    
    # Auto-adjust columns
    for col in range(1, 8):
        ws.column_dimensions[chr(64+col)].width = 20
    
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


def generate_applications_excel(applications):
    """Generate Excel file with all applications"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    from io import BytesIO
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Applications"
    
    # Headers
    headers = ['App Number', 'Customer ID', 'Service Type', 'Connection Size', 'Address', 'Status', 'Created Date']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col)
        cell.value = header
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="1976D2", end_color="1976D2", fill_type="solid")
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Data
    for row, app in enumerate(applications, 2):
        ws.cell(row=row, column=1, value=app.application_number)
        ws.cell(row=row, column=2, value=Customer.query.get(app.customer_id).customer_id if app.customer_id else 'N/A')
        ws.cell(row=row, column=3, value=app.service_type)
        ws.cell(row=row, column=4, value=app.connection_size)
        ws.cell(row=row, column=5, value=app.service_address)
        ws.cell(row=row, column=6, value=app.status)
        ws.cell(row=row, column=7, value=app.created_at.strftime('%Y-%m-%d') if app.created_at else 'N/A')
    
    # Auto-adjust columns
    for col in range(1, 8):
        ws.column_dimensions[chr(64+col)].width = 20
    
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


def generate_invoices_excel(invoices):
    """Generate Excel file with all invoices"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    from io import BytesIO
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Invoices"
    
    # Headers
    headers = ['Invoice Number', 'Customer ID', 'Amount', 'Status', 'Issue Date', 'Due Date', 'Payment Date']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col)
        cell.value = header
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="1976D2", end_color="1976D2", fill_type="solid")
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Data
    for row, invoice in enumerate(invoices, 2):
        ws.cell(row=row, column=1, value=invoice.invoice_number)
        ws.cell(row=row, column=2, value=invoice.customer_id)
        ws.cell(row=row, column=3, value=f"${invoice.total_amount:.2f}")
        ws.cell(row=row, column=4, value=invoice.payment_status)
        ws.cell(row=row, column=5, value=invoice.issue_date.strftime('%Y-%m-%d') if invoice.issue_date else 'N/A')
        ws.cell(row=row, column=6, value=invoice.due_date.strftime('%Y-%m-%d') if invoice.due_date else 'N/A')
        ws.cell(row=row, column=7, value=invoice.payment_date.strftime('%Y-%m-%d') if invoice.payment_date else 'N/A')
    
    # Auto-adjust columns
    for col in range(1, 8):
        ws.column_dimensions[chr(64+col)].width = 20
    
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
