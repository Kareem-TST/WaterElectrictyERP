"""
Export Utilities - PDF and Excel Generation
"""
from io import BytesIO
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.pdfgen import canvas
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter


def generate_invoice_pdf(invoice, customer, quotation):
    """Generate invoice PDF"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch)
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1976D2'),
        spaceAfter=30,
        alignment=1  # Center
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#1976D2'),
        spaceAfter=12
    )
    
    # Company Header
    elements.append(Paragraph("WEB BONAIRE N.V.", title_style))
    elements.append(Paragraph("Water and Energy Company Bonaire", styles['Normal']))
    elements.append(Paragraph("Kaya Grandi 87, Kralendijk, Bonaire", styles['Normal']))
    elements.append(Paragraph("Tel: +599 715 8300 | Email: info@webbonaire.com", styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Invoice Header
    elements.append(Paragraph(f"<b>INVOICE #{invoice.invoice_number}</b>", heading_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Invoice Info Table
    info_data = [
        ['Invoice Date:', invoice.issue_date.strftime('%Y-%m-%d')],
        ['Due Date:', invoice.due_date.strftime('%Y-%m-%d')],
        ['Payment Status:', invoice.payment_status.upper()],
        ['', '']
    ]
    
    # Customer Info Table
    customer_data = [
        ['Bill To:', ''],
        [f'<b>{customer.full_name}</b>', ''],
        [f'Customer ID: {customer.customer_id}', ''],
        [f'Contact: {customer.contact_phone}', ''],
        [f'Email: {customer.contact_email or "N/A"}', '']
    ]
    
    # Combine into two-column layout
    header_data = [
        [Paragraph('<b>Invoice Information</b>', styles['Normal']), 
         Paragraph('<b>Customer Information</b>', styles['Normal'])],
        [Table(info_data, colWidths=[2*inch, 2*inch]), 
         Table(customer_data, colWidths=[3*inch])],
    ]
    
    header_table = Table(header_data, colWidths=[3.5*inch, 3.5*inch])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Line Items
    elements.append(Paragraph("<b>Service Details</b>", heading_style))
    
    # Build line items from quotation
    line_items = [
        ['Description', 'Service Type', 'Amount']
    ]
    
    if quotation:
        line_items.append([
            f'Connection Fee - {quotation.service_type.title()}',
            quotation.service_type.upper(),
            f'${quotation.connection_fee:.2f}'
        ])
        if quotation.materials_cost > 0:
            line_items.append([
                'Materials & Equipment',
                'Materials',
                f'${quotation.materials_cost:.2f}'
            ])
        if quotation.labor_cost > 0:
            line_items.append([
                'Labor & Installation',
                'Labor',
                f'${quotation.labor_cost:.2f}'
            ])
    
    # Totals
    line_items.append(['', '', ''])
    line_items.append(['', '<b>TOTAL AMOUNT DUE</b>', f'<b>${invoice.total_amount:.2f}</b>'])
    
    items_table = Table(line_items, colWidths=[3.5*inch, 1.5*inch, 1.5*inch])
    items_table.setStyle(TableStyle([
        # Header row
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('TOPPADDING', (0, 0), (-1, 0), 12),
        
        # Data rows
        ('GRID', (0, 0), (-1, -3), 1, colors.grey),
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 14),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#E3F2FD')),
        ('TOPPADDING', (0, -1), (-1, -1), 12),
        ('BOTTOMPADDING', (0, -1), (-1, -1), 12),
    ]))
    
    elements.append(items_table)
    elements.append(Spacer(1, 0.4*inch))
    
    # Payment Instructions
    elements.append(Paragraph("<b>Payment Instructions</b>", heading_style))
    elements.append(Paragraph("Please make payment to:", styles['Normal']))
    elements.append(Paragraph("<b>Bank:</b> Banco di Caribe", styles['Normal']))
    elements.append(Paragraph("<b>Account Name:</b> WEB Bonaire N.V.", styles['Normal']))
    elements.append(Paragraph("<b>Account Number:</b> 123-456-7890", styles['Normal']))
    elements.append(Paragraph(f"<b>Reference:</b> Invoice #{invoice.invoice_number}", styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Footer
    elements.append(Paragraph("<i>Thank you for your business!</i>", styles['Normal']))
    elements.append(Paragraph("For questions, contact us at billing@webbonaire.com", styles['Normal']))
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer


def generate_customer_report_pdf(customer, applications, invoices):
    """Generate comprehensive customer report PDF"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#1976D2'),
        spaceAfter=20,
        alignment=1
    )
    
    elements.append(Paragraph("CUSTOMER REPORT", title_style))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Customer Info
    elements.append(Paragraph("<b>Customer Information</b>", styles['Heading2']))
    customer_data = [
        ['Customer ID:', customer.customer_id],
        ['Full Name:', customer.full_name],
        ['ID Number:', customer.id_number],
        ['Contact Phone:', customer.contact_phone],
        ['Contact Email:', customer.contact_email or 'N/A'],
        ['Customer Type:', customer.customer_type.title() if customer.customer_type else 'N/A'],
        ['Registration Date:', customer.registration_date.strftime('%Y-%m-%d')],
        ['Status:', customer.status.upper()]
    ]
    
    customer_table = Table(customer_data, colWidths=[2*inch, 4*inch])
    customer_table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(customer_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Applications
    if applications:
        elements.append(Paragraph(f"<b>Applications ({len(applications)})</b>", styles['Heading2']))
        app_data = [['App #', 'Service Type', 'Date', 'Stage', 'Status']]
        for app in applications:
            app_data.append([
                app.application_number,
                app.service_type.upper(),
                app.application_date.strftime('%Y-%m-%d'),
                app.current_stage.upper(),
                app.status
            ])
        
        app_table = Table(app_data, colWidths=[1.5*inch, 1.2*inch, 1.2*inch, 1.5*inch, 1.3*inch])
        app_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(app_table)
        elements.append(Spacer(1, 0.3*inch))
    
    # Invoices
    if invoices:
        elements.append(Paragraph(f"<b>Invoices ({len(invoices)})</b>", styles['Heading2']))
        inv_data = [['Invoice #', 'Date', 'Amount', 'Status', 'Due Date']]
        total_amount = 0
        for inv in invoices:
            inv_data.append([
                inv.invoice_number,
                inv.issue_date.strftime('%Y-%m-%d'),
                f'${inv.total_amount:.2f}',
                inv.payment_status.upper(),
                inv.due_date.strftime('%Y-%m-%d')
            ])
            total_amount += inv.total_amount
        
        inv_data.append(['', '', f'<b>${total_amount:.2f}</b>', '', ''])
        
        inv_table = Table(inv_data, colWidths=[1.5*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.2*inch])
        inv_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -2), 1, colors.grey),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(inv_table)
    
    doc.build(elements)
    buffer.seek(0)
    return buffer


def export_to_excel(data, columns, sheet_name='Data'):
    """Export data to Excel format"""
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    
    # Header style
    header_fill = PatternFill(start_color='1976D2', end_color='1976D2', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF', size=12)
    header_alignment = Alignment(horizontal='center', vertical='center')
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Write headers
    for col_num, column in enumerate(columns, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.value = column.replace('_', ' ').title()
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_alignment
        cell.border = border
    
    # Write data
    for row_num, item in enumerate(data, 2):
        for col_num, column in enumerate(columns, 1):
            cell = ws.cell(row=row_num, column=col_num)
            value = item.get(column, '')
            
            # Format datetime objects
            if hasattr(value, 'strftime'):
                value = value.strftime('%Y-%m-%d %H:%M')
            elif isinstance(value, bool):
                value = 'Yes' if value else 'No'
            elif value is None:
                value = 'N/A'
            
            cell.value = value
            cell.border = border
            cell.alignment = Alignment(horizontal='left', vertical='center')
    
    # Auto-adjust column widths
    for col_num, column in enumerate(columns, 1):
        column_letter = get_column_letter(col_num)
        max_length = len(column.replace('_', ' ').title())
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=col_num, max_col=col_num):
            cell_length = len(str(row[0].value))
            if cell_length > max_length:
                max_length = cell_length
        ws.column_dimensions[column_letter].width = min(max_length + 2, 50)
    
    # Save to buffer
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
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
