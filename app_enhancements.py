"""
Application Enhancements - Export, Activity Logging, Customer Journey
Add these routes to app.py
"""

# Additional imports needed (add to top of app.py)
"""
from flask import send_file, jsonify, make_response
from models_extensions import ActivityLog, SystemNotification
from utils_export import generate_invoice_pdf, generate_customer_report_pdf, export_to_excel
import json
"""

# ============================================
# ACTIVITY LOGGING HELPER FUNCTION
# ============================================
def log_activity(user, action_type, entity_type, entity_id, description, customer_id=None, old_value=None, new_value=None):
    """Log user activity for audit trail"""
    from models_extensions import ActivityLog
    from flask import request
    
    try:
        log = ActivityLog(
            user_id=user.id if user else None,
            user_name=user.full_name if user else 'System',
            customer_id=customer_id,
            action_type=action_type,
            entity_type=entity_type,
            entity_id=str(entity_id),
            description=description,
            old_value=json.dumps(old_value) if old_value else None,
            new_value=json.dumps(new_value) if new_value else None,
            ip_address=request.remote_addr if request else None
        )
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        print(f"Error logging activity: {e}")
        db.session.rollback()


# ============================================
# CUSTOMER JOURNEY / FULL CYCLE VIEW
# ============================================
@app.route('/customer/<customer_id>/journey')
@login_required
def customer_journey(customer_id):
    """View complete customer journey across all stages"""
    customer = Customer.query.filter_by(customer_id=customer_id).first_or_404()
    
    # Get all related data
    applications = Application.query.filter_by(customer_id=customer_id).all()
    
    # Build comprehensive journey data
    journey_data = []
    
    for app in applications:
        stages = {
            'application': {
                'stage': 1,
                'name': 'Application Submitted',
                'status': 'completed',
                'date': app.application_date,
                'data': {
                    'application_number': app.application_number,
                    'service_type': app.service_type,
                    'status': app.status
                }
            }
        }
        
        # Inspection
        if app.inspection:
            stages['inspection'] = {
                'stage': 2,
                'name': 'Site Inspection',
                'status': 'completed',
                'date': app.inspection.inspection_date,
                'data': {
                    'inspector': app.inspection.inspector.full_name if app.inspection.inspector else 'N/A',
                    'zone': app.inspection.zone_classification,
                    'feasibility': app.inspection.feasibility
                }
            }
        
        # Engineering
        if app.engineering:
            stages['engineering'] = {
                'stage': 3,
                'name': 'Engineering Design',
                'status': 'completed',
                'date': app.engineering.design_date,
                'data': {
                    'engineer': app.engineering.engineer.full_name if app.engineering.engineer else 'N/A',
                    'connection_type': app.engineering.connection_type,
                    'estimated_cost': app.engineering.estimated_cost
                }
            }
        
        # Quotation
        if app.quotation:
            stages['quotation'] = {
                'stage': 4,
                'name': 'Quotation & Approval',
                'status': app.quotation.approval_status,
                'date': app.quotation.quotation_date,
                'data': {
                    'total_cost': app.quotation.total_cost,
                    'finance_approved': app.quotation.finance_approved_by.full_name if app.quotation.finance_approved_by else 'Pending',
                    'technical_approved': app.quotation.technical_approved_by.full_name if app.quotation.technical_approved_by else 'Pending'
                }
            }
        
        # Work Orders
        work_orders = WorkOrder.query.filter_by(application_id=app.id).all()
        if work_orders:
            stages['work_order'] = {
                'stage': 5,
                'name': 'Work Order Created',
                'status': 'completed',
                'date': work_orders[0].creation_date,
                'data': {
                    'work_order_number': work_orders[0].work_order_number,
                    'assigned_to': work_orders[0].assigned_business_unit,
                    'status': work_orders[0].status
                }
            }
        
        # Installation
        installations = Installation.query.filter_by(customer_id=customer_id).all()
        if installations:
            stages['installation'] = {
                'stage': 6,
                'name': 'Installation Completed',
                'status': installations[0].status,
                'date': installations[0].installation_date or installations[0].start_time,
                'data': {
                    'technician': installations[0].technician.full_name if installations[0].technician else 'N/A',
                    'meter_serial': installations[0].meter_serial_number,
                    'business_unit': installations[0].business_unit
                }
            }
        
        # Service Activation
        activations = ServiceActivation.query.filter_by(customer_id=customer_id).all()
        if activations:
            stages['activation'] = {
                'stage': 7,
                'name': 'Service Activated',
                'status': 'completed',
                'date': activations[0].activation_date,
                'data': {
                    'service_type': activations[0].service_type,
                    'billing_start': activations[0].billing_start_date,
                    'activated_by': activations[0].activated_by_user.full_name if activations[0].activated_by_user else 'N/A'
                }
            }
        
        journey_data.append({
            'application': app,
            'stages': stages,
            'current_stage': app.current_stage,
            'progress_percent': (len(stages) / 7) * 100
        })
    
    # Get activity logs for this customer
    activity_logs = ActivityLog.query.filter_by(customer_id=customer_id).order_by(ActivityLog.timestamp.desc()).limit(50).all()
    
    # Get invoices
    invoices = Invoice.query.filter_by(customer_id=customer_id).all()
    
    return render_template('customer_journey.html',
                          customer=customer,
                          journey_data=journey_data,
                          activity_logs=activity_logs,
                          invoices=invoices)


# ============================================
# ACTIVITY LOG VIEWER
# ============================================
@app.route('/activity-logs')
@login_required
def view_activity_logs():
    """View all activity logs (super admin)"""
    if current_user.username != 'admin':
        flash('Access denied. Super admin only.', 'danger')
        return redirect(url_for('dashboard'))
    
    page = request.args.get('page', 1, type=int)
    per_page = 50
    
    # Filters
    user_filter = request.args.get('user')
    action_filter = request.args.get('action')
    entity_filter = request.args.get('entity')
    customer_filter = request.args.get('customer')
    
    query = ActivityLog.query
    
    if user_filter:
        query = query.filter(ActivityLog.user_name.contains(user_filter))
    if action_filter:
        query = query.filter_by(action_type=action_filter)
    if entity_filter:
        query = query.filter_by(entity_type=entity_filter)
    if customer_filter:
        query = query.filter_by(customer_id=customer_filter)
    
    logs = query.order_by(ActivityLog.timestamp.desc()).paginate(page=page, per_page=per_page, error_out=False)
    
    # Get unique values for filters
    action_types = db.session.query(ActivityLog.action_type).distinct().all()
    entity_types = db.session.query(ActivityLog.entity_type).distinct().all()
    
    return render_template('activity_logs.html',
                          logs=logs,
                          action_types=[at[0] for at in action_types],
                          entity_types=[et[0] for et in entity_types])


# ============================================
# EXPORT ROUTES - PDF & EXCEL
# ============================================
@app.route('/export/invoice/<int:invoice_id>/pdf')
@login_required
def export_invoice_pdf(invoice_id):
    """Export invoice as PDF"""
    invoice = Invoice.query.get_or_404(invoice_id)
    customer = Customer.query.filter_by(customer_id=invoice.customer_id).first_or_404()
    quotation = invoice.quotation_rel if hasattr(invoice, 'quotation_rel') else None
    
    # Log activity
    log_activity(current_user, 'export', 'invoice', invoice_id, 
                f'Exported invoice {invoice.invoice_number} as PDF',
                customer_id=customer.customer_id)
    
    pdf_buffer = generate_invoice_pdf(invoice, customer, quotation)
    
    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'Invoice_{invoice.invoice_number}.pdf'
    )


@app.route('/export/customer/<customer_id>/report-pdf')
@login_required
def export_customer_report_pdf(customer_id):
    """Export customer comprehensive report as PDF"""
    customer = Customer.query.filter_by(customer_id=customer_id).first_or_404()
    applications = Application.query.filter_by(customer_id=customer_id).all()
    invoices = Invoice.query.filter_by(customer_id=customer_id).all()
    
    # Log activity
    log_activity(current_user, 'export', 'customer_report', customer.id,
                f'Exported comprehensive report for customer {customer_id}',
                customer_id=customer_id)
    
    pdf_buffer = generate_customer_report_pdf(customer, applications, invoices)
    
    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'Customer_Report_{customer_id}.pdf'
    )


@app.route('/export/customers/excel')
@login_required
def export_customers_excel():
    """Export all customers to Excel"""
    customers = Customer.query.all()
    
    data = []
    columns = ['customer_id', 'full_name', 'id_number', 'contact_phone', 'contact_email', 
               'customer_type', 'status', 'registration_date']
    
    for customer in customers:
        data.append({
            'customer_id': customer.customer_id,
            'full_name': customer.full_name,
            'id_number': customer.id_number,
            'contact_phone': customer.contact_phone,
            'contact_email': customer.contact_email,
            'customer_type': customer.customer_type,
            'status': customer.status,
            'registration_date': customer.registration_date
        })
    
    # Log activity
    log_activity(current_user, 'export', 'customers', 'all',
                f'Exported {len(customers)} customers to Excel')
    
    excel_buffer = export_to_excel(data, columns, 'Customers')
    
    return send_file(
        excel_buffer,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'Customers_Export_{datetime.now().strftime("%Y%m%d")}.xlsx'
    )


@app.route('/export/applications/excel')
@login_required
def export_applications_excel():
    """Export all applications to Excel"""
    applications = Application.query.all()
    
    data = []
    columns = ['application_number', 'customer_id', 'customer_name', 'service_type', 
               'application_date', 'current_stage', 'status']
    
    for app in applications:
        data.append({
            'application_number': app.application_number,
            'customer_id': app.customer_id,
            'customer_name': app.customer.full_name,
            'service_type': app.service_type,
            'application_date': app.application_date,
            'current_stage': app.current_stage,
            'status': app.status
        })
    
    # Log activity
    log_activity(current_user, 'export', 'applications', 'all',
                f'Exported {len(applications)} applications to Excel')
    
    excel_buffer = export_to_excel(data, columns, 'Applications')
    
    return send_file(
        excel_buffer,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'Applications_Export_{datetime.now().strftime("%Y%m%d")}.xlsx'
    )


@app.route('/export/invoices/excel')
@login_required
def export_invoices_excel():
    """Export all invoices to Excel"""
    invoices = Invoice.query.all()
    
    data = []
    columns = ['invoice_number', 'customer_id', 'customer_name', 'issue_date', 
               'due_date', 'total_amount', 'payment_status', 'payment_date']
    
    for invoice in invoices:
        data.append({
            'invoice_number': invoice.invoice_number,
            'customer_id': invoice.customer_id,
            'customer_name': invoice.customer.full_name,
            'issue_date': invoice.issue_date,
            'due_date': invoice.due_date,
            'total_amount': invoice.total_amount,
            'payment_status': invoice.payment_status,
            'payment_date': invoice.payment_date
        })
    
    # Log activity
    log_activity(current_user, 'export', 'invoices', 'all',
                f'Exported {len(invoices)} invoices to Excel')
    
    excel_buffer = export_to_excel(data, columns, 'Invoices')
    
    return send_file(
        excel_buffer,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'Invoices_Export_{datetime.now().strftime("%Y%m%d")}.xlsx'
    )


# ============================================
# ADMIN PANEL - VIEW & EDIT (FIX BUTTONS)
# ============================================
@app.route('/admin/<entity_type>/<int:item_id>/view')
@login_required
def admin_view_item(entity_type, item_id):
    """View detailed information for any entity"""
    if current_user.username != 'admin':
        flash('Access denied. Super admin only.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Map entity types to models
    entity_map = {
        'customers': Customer,
        'users': User,
        'applications': Application,
        'inspections': SiteInspection,
        'engineering': Engineering,
        'quotations': Quotation,
        'invoices': Invoice,
        'meters': MeterInventory,
        'work-orders': WorkOrder,
        'installations': Installation
    }
    
    model = entity_map.get(entity_type)
    if not model:
        flash('Invalid entity type', 'danger')
        return redirect(url_for('super_admin_dashboard'))
    
    item = model.query.get_or_404(item_id)
    
    # Get related activity logs
    entity_id_field = 'customer_id' if entity_type == 'customers' else str(item_id)
    activity_logs = ActivityLog.query.filter_by(
        entity_type=entity_type.rstrip('s'),
        entity_id=entity_id_field
    ).order_by(ActivityLog.timestamp.desc()).limit(20).all()
    
    return render_template('admin_view_item.html',
                          entity_type=entity_type,
                          item=item,
                          activity_logs=activity_logs)


@app.route('/admin/<entity_type>/<int:item_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_item(entity_type, item_id):
    """Edit any entity"""
    if current_user.username != 'admin':
        flash('Access denied. Super admin only.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Map entity types to models
    entity_map = {
        'customers': Customer,
        'users': User,
        'applications': Application,
        'invoices': Invoice,
        'meters': MeterInventory,
        'work-orders': WorkOrder
    }
    
    model = entity_map.get(entity_type)
    if not model:
        flash('Invalid entity type', 'danger')
        return redirect(url_for('super_admin_dashboard'))
    
    item = model.query.get_or_404(item_id)
    
    if request.method == 'POST':
        # Store old values for audit log
        old_values = {}
        new_values = {}
        
        # Update editable fields based on entity type
        editable_fields = {
            'customers': ['full_name', 'contact_phone', 'contact_email', 'status'],
            'users': ['full_name', 'email', 'department', 'role', 'active'],
            'applications': ['status', 'current_stage'],
            'invoices': ['payment_status', 'payment_date'],
            'meters': ['status', 'location'],
            'work-orders': ['status', 'assigned_business_unit']
        }
        
        fields = editable_fields.get(entity_type, [])
        
        for field in fields:
            if field in request.form:
                old_value = getattr(item, field, None)
                new_value = request.form.get(field)
                
                # Type conversion
                if field == 'active':
                    new_value = new_value == 'true'
                
                if old_value != new_value:
                    old_values[field] = str(old_value)
                    new_values[field] = str(new_value)
                    setattr(item, field, new_value)
        
        try:
            db.session.commit()
            
            # Log activity
            log_activity(current_user, 'update', entity_type.rstrip('s'), item_id,
                        f'Updated {entity_type.rstrip("s")} #{item_id}',
                        old_value=old_values,
                        new_value=new_values)
            
            flash(f'{entity_type.title().rstrip("s")} updated successfully!', 'success')
            return redirect(url_for('admin_view_item', entity_type=entity_type, item_id=item_id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating item: {str(e)}', 'danger')
    
    return render_template('admin_edit_item.html',
                          entity_type=entity_type,
                          item=item)
