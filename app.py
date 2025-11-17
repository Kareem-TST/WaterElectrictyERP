"""
WEB Bonaire N.V. - Main Flask Application
Complete Utility Management System
"""
from flask import Flask, render_template, redirect, url_for, flash, request, session, send_file, make_response
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Customer, Application, SiteInspection, Engineering, Quotation, Invoice, Tariff
from models import WorkOrder, MeterInventory, MeterAssignment, Installation, ServiceActivation, CustomerPortalAccess
from models import ProjectBudget, ServiceSubscription, CustomerAddress
from seed_data import seed_all
from datetime import datetime, timedelta
import os

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'web-bonaire-secret-key-2025'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///web_bonaire.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ============================================
# AUTHENTICATION ROUTES
# ============================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash(f'Welcome back, {user.full_name}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    """Logout user"""
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))


# ============================================
# DASHBOARD - Department-Specific Views
# ============================================
@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard - routes to department-specific view"""
    department = current_user.department
    
    if department == 'CC':
        return redirect(url_for('customer_care_dashboard'))
    elif department == 'TSP':
        return redirect(url_for('tsp_dashboard'))
    elif department == 'Finance':
        return redirect(url_for('finance_dashboard'))
    elif department == 'Warehouse':
        return redirect(url_for('warehouse_dashboard'))
    elif department in ['BUW', 'BUE', 'BUWW']:
        return redirect(url_for('business_unit_dashboard'))
    elif department == 'CS':
        return redirect(url_for('customer_service_dashboard'))
    elif department == 'Management':
        return redirect(url_for('manager_dashboard'))
    else:
        return render_template('dashboard.html')


# ============================================
# CUSTOMER CARE (CC) - Stage 1 & 3A
# ============================================
@app.route('/cc/dashboard')
@login_required
def customer_care_dashboard():
    """Customer Care dashboard - handles customer registration and GREEN zone quotations"""
    if current_user.department != 'CC':
        flash('Access denied. Customer Care only.', 'error')
        return redirect(url_for('dashboard'))
    
    # Get recent applications
    applications = Application.query.order_by(Application.application_date.desc()).limit(10).all()
    
    # Get GREEN zone applications pending quotation
    green_pending = Application.query.join(SiteInspection).filter(
        SiteInspection.zone_classification == 'GREEN',
        Application.current_stage == 'engineering'
    ).all()
    
    # Statistics
    total_customers = Customer.query.count()
    pending_apps = Application.query.filter_by(status='submitted').count()
    
    return render_template('cc_dashboard.html',
                         applications=applications,
                         green_pending=green_pending,
                         total_customers=total_customers,
                         pending_apps=pending_apps)


@app.route('/cc/new-customer', methods=['GET', 'POST'])
@login_required
def new_customer():
    """Create new customer and application"""
    if current_user.department != 'CC':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        # Generate customer ID (YYMM + sequence)
        now = datetime.now()
        year_month = now.strftime('%y%m')
        
        # Get last customer for this month
        last_customer = Customer.query.filter(
            Customer.customer_id.like(f'{year_month}%')
        ).order_by(Customer.customer_id.desc()).first()
        
        if last_customer:
            last_seq = int(last_customer.customer_id[-6:])
            new_seq = last_seq + 1
        else:
            new_seq = 1
        
        customer_id = f"{year_month}{str(new_seq).zfill(6)}"
        
        # Create customer
        customer = Customer(
            customer_id=customer_id,
            full_name=request.form.get('full_name'),
            id_number=request.form.get('id_number'),
            contact_phone=request.form.get('contact_phone'),
            contact_email=request.form.get('contact_email'),
            customer_type=request.form.get('customer_type'),
            created_by=current_user.id
        )
        db.session.add(customer)
        
        # Create address
        from models import CustomerAddress
        address = CustomerAddress(
            customer_id=customer_id,
            property_type=request.form.get('property_type'),
            building_type=request.form.get('building_type'),
            location_description=request.form.get('location_description'),
            ownership_status=request.form.get('ownership_status')
        )
        db.session.add(address)
        
        # Create application
        app_number = f"APP-{year_month}-{str(new_seq).zfill(4)}"
        application = Application(
            application_number=app_number,
            customer_id=customer_id,
            service_type=request.form.get('service_type'),
            status='submitted',
            current_stage='registration',
            created_by=current_user.id
        )
        db.session.add(application)
        
        db.session.commit()
        
        flash(f'✅ Customer {customer_id} created successfully! Application {app_number} submitted.', 'success')
        return redirect(url_for('customer_care_dashboard'))
    
    return render_template('cc_new_customer.html')


@app.route('/cc/application/<int:app_id>')
@login_required
def view_application(app_id):
    """View application details"""
    application = Application.query.get_or_404(app_id)
    customer = Customer.query.filter_by(customer_id=application.customer_id).first()
    inspection = SiteInspection.query.filter_by(application_id=app_id).first()
    engineering = Engineering.query.filter_by(application_id=app_id).first()
    quotation = Quotation.query.filter_by(application_id=app_id).first()
    
    return render_template('view_application.html',
                         application=application,
                         customer=customer,
                         inspection=inspection,
                         engineering=engineering,
                         quotation=quotation)


# ============================================
# TSP (Technical Support & Procurement) - Stage 2 & 3B
# ============================================
@app.route('/tsp/dashboard')
@login_required
def tsp_dashboard():
    """TSP dashboard - handles inspections and GRAY/RED zone engineering"""
    if current_user.department != 'TSP':
        flash('Access denied. TSP only.', 'error')
        return redirect(url_for('dashboard'))
    
    # Get applications pending inspection
    pending_inspection = Application.query.filter_by(
        current_stage='registration',
        status='submitted'
    ).order_by(Application.application_date.desc()).all()
    
    # Get GRAY/RED applications pending engineering
    pending_engineering = Application.query.join(SiteInspection).filter(
        SiteInspection.zone_classification.in_(['GRAY', 'RED']),
        Application.current_stage == 'inspection'
    ).all()
    
    # Active engineering projects
    active_projects = Engineering.query.filter_by(
        preliminary_completed=False
    ).all()
    
    return render_template('tsp_dashboard.html',
                         pending_inspection=pending_inspection,
                         pending_engineering=pending_engineering,
                         active_projects=active_projects)


@app.route('/tsp/inspection/<int:app_id>', methods=['GET', 'POST'])
@login_required
def create_inspection(app_id):
    """Create site inspection and zone classification"""
    if current_user.department != 'TSP':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    application = Application.query.get_or_404(app_id)
    
    if request.method == 'POST':
        inspection = SiteInspection(
            application_id=app_id,
            inspection_date=datetime.now(),
            inspector_id=current_user.id,
            gps_latitude=float(request.form.get('gps_latitude', 0)),
            gps_longitude=float(request.form.get('gps_longitude', 0)),
            zone_classification=request.form.get('zone_classification'),
            nearest_transformer_id=request.form.get('nearest_transformer_id'),
            distance_to_transformer=float(request.form.get('distance_to_transformer', 0)),
            grid_capacity_available=float(request.form.get('grid_capacity', 0)),
            access_route_description=request.form.get('access_route'),
            infrastructure_notes=request.form.get('infrastructure_notes'),
            completed=True
        )
        db.session.add(inspection)
        
        # Update application stage
        application.current_stage = 'inspection'
        application.status = 'inspection_completed'
        
        db.session.commit()
        
        flash(f'✅ Inspection completed. Zone classified as {inspection.zone_classification}', 'success')
        return redirect(url_for('tsp_dashboard'))
    
    return render_template('tsp_inspection.html', application=application)


@app.route('/tsp/engineering/<int:app_id>', methods=['GET', 'POST'])
@login_required
def create_engineering(app_id):
    """Create preliminary engineering (GRAY/RED zones)"""
    if current_user.department != 'TSP':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    application = Application.query.get_or_404(app_id)
    inspection = SiteInspection.query.filter_by(application_id=app_id).first()
    
    if not inspection:
        flash('Inspection must be completed first.', 'error')
        return redirect(url_for('tsp_dashboard'))
    
    if request.method == 'POST':
        engineering = Engineering(
            application_id=app_id,
            inspection_id=inspection.id,
            engineer_id=current_user.id,
            zone=inspection.zone_classification,
            preliminary_completed=True,
            cable_length_required=float(request.form.get('cable_length', 0)),
            cable_gauge=request.form.get('cable_gauge'),
            transformer_upgrade_needed='transformer_upgrade' in request.form,
            transformer_capacity_kva=float(request.form.get('transformer_kva', 0)),
            estimated_labor_hours=float(request.form.get('labor_hours', 0)),
            preliminary_cost_estimate=float(request.form.get('total_cost', 0)),
            budget_aansluitkosten=float(request.form.get('connection_costs', 0)),
            budget_netuitbreiding=float(request.form.get('network_expansion', 0)),
            web_subsidy_amount=float(request.form.get('web_subsidy', 0)),
            customer_contribution=float(request.form.get('customer_contribution', 0))
        )
        db.session.add(engineering)
        
        # Update application
        application.current_stage = 'engineering'
        application.status = 'pending_quotation'
        
        db.session.commit()
        
        flash('✅ Preliminary engineering completed. Ready for quotation.', 'success')
        return redirect(url_for('tsp_dashboard'))
    
    return render_template('tsp_engineering.html', application=application, inspection=inspection)


# ============================================
# FINANCE - Stage 4 & Approval Workflow
# ============================================
@app.route('/finance/dashboard')
@login_required
def finance_dashboard():
    """Finance dashboard - tariffs, quotations, invoices"""
    if current_user.department != 'Finance':
        flash('Access denied. Finance only.', 'error')
        return redirect(url_for('dashboard'))
    
    # Get pending quotations for approval (if manager)
    pending_quotations = []
    if current_user.role == 'manager':
        pending_quotations = Quotation.query.filter_by(
            finance_manager_approved=False,
            status='pending_approval'
        ).all()
    
    # Recent invoices
    recent_invoices = Invoice.query.order_by(Invoice.issue_date.desc()).limit(10).all()
    
    # Payment statistics
    total_pending = Invoice.query.filter_by(payment_status='pending').count()
    total_paid = Invoice.query.filter_by(payment_status='paid').count()
    
    return render_template('finance_dashboard.html',
                         pending_quotations=pending_quotations,
                         recent_invoices=recent_invoices,
                         total_pending=total_pending,
                         total_paid=total_paid)


@app.route('/finance/quotation/<int:quot_id>/approve', methods=['POST'])
@login_required
def approve_quotation_finance(quot_id):
    """Finance Manager approves quotation (step 1 of 2-stage approval)"""
    if current_user.department != 'Finance' or current_user.role != 'manager':
        flash('Access denied. Finance Manager only.', 'error')
        return redirect(url_for('dashboard'))
    
    quotation = Quotation.query.get_or_404(quot_id)
    
    quotation.finance_manager_approved = True
    quotation.finance_manager_id = current_user.id
    quotation.finance_approval_date = datetime.now()
    quotation.finance_comments = request.form.get('comments', '')
    
    # Check if technical also approved
    if quotation.technical_manager_approved:
        quotation.status = 'approved'
    
    db.session.commit()
    
    flash('✅ Quotation approved by Finance Manager. Awaiting technical approval.', 'success')
    return redirect(url_for('finance_dashboard'))


@app.route('/finance/invoice/<int:invoice_id>/mark-paid', methods=['POST'])
@login_required
def mark_invoice_paid(invoice_id):
    """Mark invoice as paid"""
    if current_user.department != 'Finance':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    invoice = Invoice.query.get_or_404(invoice_id)
    invoice.payment_status = 'paid'
    invoice.payment_date = datetime.now()
    invoice.payment_method = request.form.get('payment_method', 'bank_transfer')
    
    db.session.commit()
    
    flash(f'✅ Invoice {invoice.invoice_number} marked as paid.', 'success')
    return redirect(url_for('finance_dashboard'))


# ============================================
# MANAGER DASHBOARD - Approval & Oversight
# ============================================
@app.route('/manager/dashboard')
@login_required
def manager_dashboard():
    """Manager dashboard with approval workflow and project oversight"""
    if current_user.role not in ['manager', 'admin']:
        flash('Access denied. Managers only.', 'error')
        return redirect(url_for('dashboard'))
    
    # Get all quotations pending approval
    all_quotations = Quotation.query.filter_by(status='pending_approval').all()
    
    # Pending finance approval
    pending_finance = [q for q in all_quotations if not q.finance_manager_approved]
    
    # Pending technical approval (finance already approved)
    pending_technical = [q for q in all_quotations if q.finance_manager_approved and not q.technical_manager_approved]
    
    # Budget alerts
    from models import ProjectBudget
    budget_alerts = ProjectBudget.query.filter(
        ProjectBudget.remaining_amount / ProjectBudget.allocated_amount * 100 < ProjectBudget.threshold_alert_percentage
    ).all()
    
    # Active projects
    active_engineering = Engineering.query.filter_by(final_completed=False).all()
    
    return render_template('manager_dashboard.html',
                         pending_finance=pending_finance,
                         pending_technical=pending_technical,
                         budget_alerts=budget_alerts,
                         active_engineering=active_engineering)


@app.route('/manager/quotation/<int:quot_id>/approve-technical', methods=['POST'])
@login_required
def approve_quotation_technical(quot_id):
    """Technical Manager approves quotation (step 2 of 2-stage approval)"""
    if current_user.role not in ['manager', 'admin']:
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    quotation = Quotation.query.get_or_404(quot_id)
    
    if not quotation.finance_manager_approved:
        flash('Finance approval required first.', 'warning')
        return redirect(url_for('manager_dashboard'))
    
    quotation.technical_manager_approved = True
    quotation.technical_manager_id = current_user.id
    quotation.technical_approval_date = datetime.now()
    quotation.technical_comments = request.form.get('comments', '')
    quotation.status = 'approved'
    
    db.session.commit()
    
    flash('✅ Quotation fully approved (Finance + Technical). Ready to send to customer.', 'success')
    return redirect(url_for('manager_dashboard'))


# ============================================
# WAREHOUSE - Stage 5
# ============================================
@app.route('/warehouse/dashboard')
@login_required
def warehouse_dashboard():
    """Warehouse dashboard - meter assignment and work orders"""
    if current_user.department != 'Warehouse':
        flash('Access denied. Warehouse only.', 'error')
        return redirect(url_for('dashboard'))
    
    # Applications ready for work order (payment received)
    ready_for_wo = Invoice.query.filter_by(payment_status='paid').all()
    paid_apps = [inv.quotation.application for inv in ready_for_wo if not WorkOrder.query.filter_by(application_id=inv.quotation.application_id).first()]
    
    # Active work orders
    active_work_orders = WorkOrder.query.filter_by(status='pending').all()
    
    # Meter inventory
    available_electric_meters = MeterInventory.query.filter_by(
        meter_type='electricity_three_phase',
        status='in_stock'
    ).count()
    
    available_water_meters = MeterInventory.query.filter_by(
        meter_type='water',
        status='in_stock'
    ).count()
    
    return render_template('warehouse_dashboard.html',
                         paid_apps=paid_apps,
                         active_work_orders=active_work_orders,
                         available_electric_meters=available_electric_meters,
                         available_water_meters=available_water_meters)


@app.route('/warehouse/create-work-order/<int:app_id>', methods=['GET', 'POST'])
@login_required
def create_work_order(app_id):
    """Create work order and assign meters"""
    if current_user.department != 'Warehouse':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    application = Application.query.get_or_404(app_id)
    customer = Customer.query.filter_by(customer_id=application.customer_id).first()
    engineering = Engineering.query.filter_by(application_id=app_id).first()
    
    if request.method == 'POST':
        # Generate work order number
        now = datetime.now()
        wo_number = f"WO-{now.strftime('%y%m')}-{str(WorkOrder.query.count() + 1).zfill(4)}"
        
        # Determine business unit
        service_type = application.service_type
        if service_type == 'electricity':
            bu = 'BUE'
        elif service_type == 'water':
            bu = 'BUW'
        else:
            bu = 'BUE'  # Default for 'both'
        
        # Create work order
        work_order = WorkOrder(
            work_order_number=wo_number,
            application_id=app_id,
            customer_id=application.customer_id,
            engineering_id=engineering.id if engineering else None,
            connection_address=customer.addresses[0].location_description if customer.addresses else 'N/A',
            work_scope_description=request.form.get('work_scope', 'Standard installation'),
            assigned_business_unit=bu,
            status='pending',
            scheduled_date=datetime.now() + timedelta(days=7)
        )
        db.session.add(work_order)
        db.session.flush()
        
        # Assign meters
        if service_type in ['electricity', 'both']:
            elec_meter = MeterInventory.query.filter_by(
                meter_type='electricity_three_phase',
                status='in_stock'
            ).first()
            
            if elec_meter:
                elec_meter.status = 'assigned'
                assignment = MeterAssignment(
                    meter_id=elec_meter.id,
                    customer_id=application.customer_id,
                    work_order_id=work_order.id,
                    assigned_by=current_user.id,
                    service_type='electricity'
                )
                db.session.add(assignment)
        
        if service_type in ['water', 'both']:
            water_meter = MeterInventory.query.filter_by(
                meter_type='water',
                status='in_stock'
            ).first()
            
            if water_meter:
                water_meter.status = 'assigned'
                assignment = MeterAssignment(
                    meter_id=water_meter.id,
                    customer_id=application.customer_id,
                    work_order_id=work_order.id,
                    assigned_by=current_user.id,
                    service_type='water'
                )
                db.session.add(assignment)
        
        # Update application
        application.current_stage = 'warehouse'
        application.status = 'work_order_created'
        
        db.session.commit()
        
        flash(f'✅ Work Order {wo_number} created and meters assigned!', 'success')
        return redirect(url_for('warehouse_dashboard'))
    
    return render_template('warehouse_create_wo.html',
                         application=application,
                         customer=customer,
                         engineering=engineering)


# ============================================
# BUSINESS UNITS - Stage 6
# ============================================
@app.route('/bu/dashboard')
@login_required
def business_unit_dashboard():
    """Business Unit dashboard - installation work"""
    if current_user.department not in ['BUW', 'BUE', 'BUWW']:
        flash('Access denied. Business Units only.', 'error')
        return redirect(url_for('dashboard'))
    
    # Get work orders for this business unit
    my_work_orders = WorkOrder.query.filter_by(
        assigned_business_unit=current_user.department,
        status='pending'
    ).all()
    
    # Completed installations
    completed = Installation.query.filter_by(
        business_unit=current_user.department,
        status='completed'
    ).order_by(Installation.installation_date.desc()).limit(10).all()
    
    return render_template('bu_dashboard.html',
                         my_work_orders=my_work_orders,
                         completed=completed)


@app.route('/bu/installation/<int:wo_id>', methods=['GET', 'POST'])
@login_required
def complete_installation(wo_id):
    """Complete installation and record details"""
    if current_user.department not in ['BUW', 'BUE', 'BUWW']:
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    work_order = WorkOrder.query.get_or_404(wo_id)
    
    if request.method == 'POST':
        # Get assigned meter
        meter_assignment = MeterAssignment.query.filter_by(work_order_id=wo_id).first()
        meter = MeterInventory.query.get(meter_assignment.meter_id) if meter_assignment else None
        
        # Create installation record
        installation = Installation(
            work_order_id=wo_id,
            customer_id=work_order.customer_id,
            meter_serial_number=meter.meter_serial_number if meter else 'N/A',
            business_unit=current_user.department,
            installation_date=datetime.now(),
            technician_id=current_user.id,
            start_time=datetime.now() - timedelta(hours=2),
            completion_time=datetime.now(),
            initial_meter_reading=float(request.form.get('initial_reading', 0)),
            test_results=request.form.get('test_results', ''),
            status='completed',
            completion_notes=request.form.get('completion_notes', '')
        )
        db.session.add(installation)
        
        # Update work order
        work_order.status = 'completed'
        
        # Update meter status
        if meter:
            meter.status = 'installed'
        
        # Update application
        application = Application.query.get(work_order.application_id)
        application.current_stage = 'installation'
        application.status = 'installation_completed'
        
        db.session.commit()
        
        flash(f'✅ Installation completed for Work Order {work_order.work_order_number}!', 'success')
        return redirect(url_for('business_unit_dashboard'))
    
    return render_template('bu_installation.html', work_order=work_order)


# ============================================
# CUSTOMER SERVICE - Stage 7
# ============================================
@app.route('/cs/dashboard')
@login_required
def customer_service_dashboard():
    """Customer Service dashboard - service activation"""
    if current_user.department != 'CS':
        flash('Access denied. Customer Service only.', 'error')
        return redirect(url_for('dashboard'))
    
    # Get completed installations pending activation
    completed_installations = Installation.query.filter_by(
        status='completed'
    ).all()
    
    pending_activation = [inst for inst in completed_installations 
                         if not ServiceActivation.query.filter_by(installation_id=inst.id).first()]
    
    # Recent activations
    recent_activations = ServiceActivation.query.order_by(
        ServiceActivation.activation_date.desc()
    ).limit(10).all()
    
    return render_template('cs_dashboard.html',
                         pending_activation=pending_activation,
                         recent_activations=recent_activations)


@app.route('/cs/activate/<int:inst_id>', methods=['POST'])
@login_required
def activate_service(inst_id):
    """Activate service and create customer portal access"""
    if current_user.department != 'CS':
        flash('Access denied.', 'error')
        return redirect(url_for('dashboard'))
    
    installation = Installation.query.get_or_404(inst_id)
    
    # Create service activation
    activation = ServiceActivation(
        customer_id=installation.customer_id,
        installation_id=inst_id,
        service_type=request.form.get('service_type', 'electricity'),
        activation_date=datetime.now(),
        billing_start_date=datetime.now(),
        activated_by=current_user.id,
        navision_sync_status='pending',
        navision_account_number=f'NAV-{installation.customer_id}'
    )
    db.session.add(activation)
    
    # Update application
    work_order = WorkOrder.query.get(installation.work_order_id)
    application = Application.query.get(work_order.application_id)
    application.current_stage = 'activation'
    application.status = 'completed'
    
    # Create notification
    from models import Notification
    notification = Notification(
        customer_id=installation.customer_id,
        notification_type='activation',
        message_content=f'Your service has been activated! Welcome to WEB Bonaire.',
        delivery_method='email',
        read_status=False
    )
    db.session.add(notification)
    
    db.session.commit()
    
    flash(f'✅ Service activated for customer {installation.customer_id}!', 'success')
    return redirect(url_for('customer_service_dashboard'))


# ============================================
# UTILITY ROUTES
# ============================================
@app.route('/tariffs')
@login_required
def view_tariffs():
    """View all tariffs"""
    electricity_tariffs = Tariff.query.filter_by(service_type='electricity').all()
    water_tariffs = Tariff.query.filter_by(service_type='water').all()
    
    return render_template('tariffs.html',
                         electricity_tariffs=electricity_tariffs,
                         water_tariffs=water_tariffs)


# ============================================
# ERROR HANDLERS
# ============================================
@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500


# ============================================
# CLI COMMANDS
# ============================================
@app.cli.command()
def seed():
    """Seed the database with demo data"""
    seed_all(app)


@app.cli.command()
def resetdb():
    """Reset the database"""
    db.drop_all()
    db.create_all()
    print("Database reset complete!")


# ============================================
# RUN APPLICATION
# ============================================
# ============================================
# CUSTOMER SELF-SERVICE PORTAL - UPDATED INDEX
# ============================================
@app.route('/')
def index():
    """Public landing page with customer registration option"""
    return render_template('public_index.html')

@app.route('/customer/register', methods=['GET', 'POST'])
def customer_register():
    """Public customer registration form"""
    if request.method == 'POST':
        from werkzeug.security import generate_password_hash
        import secrets
        import string
        
        # Generate customer ID
        now = datetime.now()
        year_month = now.strftime('%y%m')
        
        last_customer = Customer.query.filter(
            Customer.customer_id.like(f'{year_month}%')
        ).order_by(Customer.customer_id.desc()).first()
        
        if last_customer:
            last_seq = int(last_customer.customer_id[-6:])
            new_seq = last_seq + 1
        else:
            new_seq = 1
        
        customer_id = f"{year_month}{str(new_seq).zfill(6)}"
        
        # Generate random password
        password = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(10))
        
        # Create customer
        customer = Customer(
            customer_id=customer_id,
            full_name=request.form.get('full_name'),
            id_number=request.form.get('id_number'),
            contact_phone=request.form.get('contact_phone'),
            contact_email=request.form.get('contact_email'),
            customer_type=request.form.get('customer_type')
        )
        db.session.add(customer)
        
        # Create customer portal access
        portal_access = CustomerPortalAccess(
            customer_id=customer_id,
            username=customer_id,
            password_hash=generate_password_hash(password),
            features_enabled='{"meter_readings": true, "invoices": true, "applications": true}'
        )
        db.session.add(portal_access)
        
        # Create address
        address = CustomerAddress(
            customer_id=customer_id,
            property_type=request.form.get('property_type'),
            building_type=request.form.get('building_type'),
            location_description=request.form.get('location_description'),
            gps_latitude=float(request.form.get('gps_latitude', 0)) if request.form.get('gps_latitude') else None,
            gps_longitude=float(request.form.get('gps_longitude', 0)) if request.form.get('gps_longitude') else None,
            ownership_status=request.form.get('ownership_status')
        )
        db.session.add(address)
        
        # Create application
        app_number = f"APP-{year_month}-{str(new_seq).zfill(4)}"
        application = Application(
            application_number=app_number,
            customer_id=customer_id,
            service_type=request.form.get('service_type'),
            status='submitted',
            current_stage='registration'
        )
        db.session.add(application)
        
        db.session.commit()
        
        flash(f'✅ Registration Successful!<br><br><strong>Your Customer ID:</strong> {customer_id}<br><strong>Your Password:</strong> {password}<br><strong>Application Number:</strong> {app_number}<br><br><em>Please save these credentials!</em>', 'success')
        
        return redirect(url_for('customer_login'))
    
    return render_template('customer_register.html')

@app.route('/customer/login', methods=['GET', 'POST'])
def customer_login():
    """Customer portal login"""
    from werkzeug.security import check_password_hash
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        portal_access = CustomerPortalAccess.query.filter_by(username=username).first()
        
        if portal_access and check_password_hash(portal_access.password_hash, password):
            portal_access.last_login = datetime.now()
            db.session.commit()
            return redirect(url_for('customer_portal', customer_id=portal_access.customer_id))
        else:
            flash('Invalid Customer ID or password', 'error')
    
    return render_template('customer_login.html')

@app.route('/customer/portal/<customer_id>')
def customer_portal(customer_id):
    """Customer portal dashboard"""
    customer = Customer.query.filter_by(customer_id=customer_id).first_or_404()
    applications = Application.query.filter_by(customer_id=customer_id).all()
    subscriptions = ServiceSubscription.query.filter_by(customer_id=customer_id).all()
    
    return render_template('customer_portal.html',
                         customer=customer,
                         applications=applications,
                         subscriptions=subscriptions)


# ============================================
# SUPER ADMIN PANEL
# ============================================
@app.route('/admin/dashboard')
@login_required
def super_admin_dashboard():
    """Super admin main dashboard"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    total_users = User.query.count()
    total_customers = Customer.query.count()
    total_applications = Application.query.count()
    total_invoices = Invoice.query.count()
    
    recent_applications = Application.query.order_by(Application.application_date.desc()).limit(5).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    
    pending_approvals = Quotation.query.filter(
        (Quotation.finance_manager_approved == False) | (Quotation.technical_manager_approved == False)
    ).count()
    
    pending_activations = Installation.query.filter_by(status='completed').count()
    
    return render_template('super_admin_dashboard.html',
                         total_users=total_users,
                         total_customers=total_customers,
                         total_applications=total_applications,
                         total_invoices=total_invoices,
                         recent_applications=recent_applications,
                         recent_users=recent_users,
                         pending_approvals=pending_approvals,
                         pending_activations=pending_activations)

@app.route('/admin/users')
@login_required
def admin_users():
    """Manage all users"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    users = User.query.all()
    return render_template('admin_users.html', users=users)

@app.route('/admin/customers')
@login_required
def admin_customers():
    """View all customers"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    customers = Customer.query.all()
    return render_template('admin_data_table.html',
                         title='Customer Database',
                         items=customers,
                         columns=['customer_id', 'full_name', 'contact_phone', 'customer_type', 'status'])

@app.route('/admin/applications')
@login_required
def admin_applications():
    """View all applications"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    applications = Application.query.all()
    return render_template('admin_data_table.html',
                         title='All Applications',
                         items=applications,
                         columns=['application_number', 'customer_id', 'service_type', 'current_stage', 'status'])

@app.route('/admin/inspections')
@login_required
def admin_inspections():
    """View all inspections"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    inspections = SiteInspection.query.all()
    return render_template('admin_data_table.html',
                         title='All Inspections',
                         items=inspections,
                         columns=['application_id', 'zone_classification', 'inspection_date', 'completed'])

@app.route('/admin/engineering')
@login_required
def admin_engineering():
    """View all engineering projects"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    engineering = Engineering.query.all()
    return render_template('admin_data_table.html',
                         title='Engineering Projects',
                         items=engineering,
                         columns=['application_id', 'zone', 'customer_contribution', 'preliminary_completed', 'final_completed'])

@app.route('/admin/quotations')
@login_required
def admin_quotations():
    """View all quotations"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    quotations = Quotation.query.all()
    return render_template('admin_data_table.html',
                         title='All Quotations',
                         items=quotations,
                         columns=['quotation_number', 'total_amount', 'status', 'finance_manager_approved', 'technical_manager_approved'])

@app.route('/admin/invoices')
@login_required
def admin_invoices():
    """View all invoices"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    invoices = Invoice.query.all()
    return render_template('admin_data_table.html',
                         title='All Invoices',
                         items=invoices,
                         columns=['invoice_number', 'customer_id', 'total_amount', 'payment_status', 'issue_date'])

@app.route('/admin/meters')
@login_required
def admin_meters():
    """View meter inventory"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    meters = MeterInventory.query.all()
    return render_template('admin_data_table.html',
                         title='Meter Inventory',
                         items=meters,
                         columns=['meter_serial_number', 'meter_type', 'status', 'location_in_warehouse'])

@app.route('/admin/work-orders')
@login_required
def admin_work_orders():
    """View all work orders"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    work_orders = WorkOrder.query.all()
    return render_template('admin_data_table.html',
                         title='All Work Orders',
                         items=work_orders,
                         columns=['work_order_number', 'customer_id', 'assigned_business_unit', 'status', 'creation_date'])

@app.route('/admin/installations')
@login_required
def admin_installations():
    """View all installations"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    installations = Installation.query.all()
    return render_template('admin_data_table.html',
                         title='All Installations',
                         items=installations,
                         columns=['customer_id', 'meter_serial_number', 'business_unit', 'status', 'installation_date'])

@app.route('/admin/tariffs')
@login_required
def admin_tariffs():
    """View all tariffs"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    tariffs = Tariff.query.all()
    return render_template('admin_data_table.html',
                         title='Tariff Management',
                         items=tariffs,
                         columns=['service_type', 'connection_size', 'fixed_fee_monthly', 'variable_rate', 'connection_fee'])

@app.route('/admin/reports')
@login_required
def admin_reports():
    """System reports and analytics"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    stats = {
        'total_customers': Customer.query.count(),
        'active_subscriptions': ServiceSubscription.query.filter_by(status='active').count(),
        'pending_applications': Application.query.filter(Application.status.like('%pending%')).count(),
        'green_zone': SiteInspection.query.filter_by(zone_classification='GREEN').count(),
        'gray_zone': SiteInspection.query.filter_by(zone_classification='GRAY').count(),
        'red_zone': SiteInspection.query.filter_by(zone_classification='RED').count(),
        'paid_invoices': Invoice.query.filter_by(payment_status='paid').count(),
        'pending_invoices': Invoice.query.filter_by(payment_status='pending').count(),
    }
    
    return render_template('admin_reports.html', stats=stats)

@app.route('/admin/view/<entity_type>/<int:item_id>')
@login_required
def admin_view_item(entity_type, item_id):
    """View details of any entity"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    # Map entity types to models
    entity_map = {
        'customers': Customer,
        'applications': Application,
        'inspections': SiteInspection,
        'quotations': Quotation,
        'invoices': Invoice,
        'meters': MeterInventory,
        'work_orders': WorkOrder,
        'installations': Installation,
        'activations': ServiceActivation,
        'users': User,
        'tariffs': Tariff
    }
    
    model = entity_map.get(entity_type)
    if not model:
        flash('Invalid entity type', 'error')
        return redirect(url_for('super_admin_dashboard'))
    
    item = model.query.get_or_404(item_id)
    
    return render_template('admin_view_item.html',
                         entity_type=entity_type,
                         item=item)

@app.route('/admin/edit/<entity_type>/<int:item_id>', methods=['GET', 'POST'])
@login_required
def admin_edit_item(entity_type, item_id):
    """Edit any entity"""
    if current_user.username != 'admin':
        flash('Super Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    # Map entity types to models
    entity_map = {
        'customers': Customer,
        'applications': Application,
        'inspections': SiteInspection,
        'quotations': Quotation,
        'invoices': Invoice,
        'meters': MeterInventory,
        'work_orders': WorkOrder,
        'installations': Installation,
        'activations': ServiceActivation,
        'users': User,
        'tariffs': Tariff
    }
    
    model = entity_map.get(entity_type)
    if not model:
        flash('Invalid entity type', 'error')
        return redirect(url_for('super_admin_dashboard'))
    
    item = model.query.get_or_404(item_id)
    
    if request.method == 'POST':
        # Update item attributes from form data
        for key, value in request.form.items():
            if hasattr(item, key) and key != 'id':
                setattr(item, key, value)
        
        try:
            db.session.commit()
            flash(f'{entity_type.title()} updated successfully', 'success')
            return redirect(url_for('admin_view_item', entity_type=entity_type, item_id=item_id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating {entity_type}: {str(e)}', 'error')
    
    return render_template('admin_edit_item.html',
                         entity_type=entity_type,
                         item=item)


# ============================================
# EXPORT FUNCTIONALITY (PDF & EXCEL)
# ============================================
@app.route('/export/application/<int:app_id>/pdf')
@login_required
def export_application_pdf(app_id):
    """Export application details as PDF"""
    from utils_export import generate_application_pdf
    
    application = Application.query.get_or_404(app_id)
    customer = Customer.query.get(application.customer_id)
    inspection = SiteInspection.query.filter_by(application_id=app_id).first()
    
    pdf_buffer = generate_application_pdf(application, customer, inspection)
    
    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'Application_{application.application_number}.pdf'
    )

@app.route('/export/invoice/<int:invoice_id>/pdf')
@login_required
def export_invoice_pdf(invoice_id):
    """Export invoice as PDF"""
    from utils_export import generate_invoice_pdf
    
    invoice = Invoice.query.get_or_404(invoice_id)
    quotation = Quotation.query.get(invoice.quotation_id)
    customer = Customer.query.filter_by(customer_id=invoice.customer_id).first()
    
    pdf_buffer = generate_invoice_pdf(invoice, customer, quotation)
    
    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'Invoice_{invoice.invoice_number}.pdf'
    )

@app.route('/export/customer/<customer_id>/pdf')
@login_required
def export_customer_pdf(customer_id):
    """Export customer report as PDF"""
    from utils_export import generate_customer_report_pdf
    
    customer = Customer.query.filter_by(customer_id=customer_id).first_or_404()
    applications = Application.query.filter_by(customer_id=customer.id).all()
    
    pdf_buffer = generate_customer_report_pdf(customer, applications)
    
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
    from utils_export import generate_customers_excel
    
    customers = Customer.query.all()
    excel_buffer = generate_customers_excel(customers)
    
    return send_file(
        excel_buffer,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'Customers_{datetime.now().strftime("%Y%m%d")}.xlsx'
    )

@app.route('/export/applications/excel')
@login_required
def export_applications_excel():
    """Export all applications to Excel"""
    from utils_export import generate_applications_excel
    
    applications = Application.query.all()
    excel_buffer = generate_applications_excel(applications)
    
    return send_file(
        excel_buffer,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'Applications_{datetime.now().strftime("%Y%m%d")}.xlsx'
    )

@app.route('/export/invoices/excel')
@login_required
def export_invoices_excel():
    """Export all invoices to Excel"""
    from utils_export import generate_invoices_excel
    
    invoices = Invoice.query.all()
    excel_buffer = generate_invoices_excel(invoices)
    
    return send_file(
        excel_buffer,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'Invoices_{datetime.now().strftime("%Y%m%d")}.xlsx'
    )


# ============================================
# PUBLIC APPLICATION TRACKER
# ============================================
@app.route('/track-application')
def track_application():
    """Public application tracker - no login required"""
    search_type = request.args.get('search_type', '')
    search_value = request.args.get('search_value', '')
    
    result = None
    error_message = None
    
    if search_type and search_value:
        try:
            if search_type == 'customer_id':
                customer = Customer.query.filter_by(customer_id=search_value).first()
                if customer:
                    applications = Application.query.filter_by(customer_id=customer.id).all()
                    result = {
                        'customer': customer,
                        'applications': applications
                    }
                else:
                    error_message = f"No customer found with ID: {search_value}"
                    
            elif search_type == 'app_number':
                application = Application.query.filter_by(application_number=search_value).first()
                if application:
                    result = {
                        'customer': Customer.query.get(application.customer_id),
                        'applications': [application]
                    }
                else:
                    error_message = f"No application found with number: {search_value}"
                    
            elif search_type == 'meter_number':
                assignment = MeterAssignment.query.filter_by(meter_id=search_value).first()
                if assignment:
                    application = Application.query.get(assignment.application_id)
                    result = {
                        'customer': Customer.query.get(application.customer_id),
                        'applications': [application]
                    }
                else:
                    error_message = f"No meter assignment found for: {search_value}"
        except Exception as e:
            error_message = f"Error searching: {str(e)}"
    
    # Get detailed status for each application
    if result and result.get('applications'):
        for app in result['applications']:
            # Get all related records
            app.inspection = SiteInspection.query.filter_by(application_id=app.id).first()
            app.engineering = Engineering.query.filter_by(application_id=app.id).first()
            app.quotations = Quotation.query.filter_by(application_id=app.id).all()
            app.invoices = Invoice.query.filter_by(application_id=app.id).all()
            app.meter = MeterAssignment.query.filter_by(application_id=app.id).first()
            app.work_order = WorkOrder.query.filter_by(application_id=app.id).first()
            app.installation = Installation.query.filter_by(work_order_id=app.work_order.id).first() if app.work_order else None
            app.activation = ServiceActivation.query.filter_by(application_id=app.id).first()
    
    return render_template('track_application.html', 
                         result=result, 
                         error_message=error_message,
                         search_type=search_type,
                         search_value=search_value)


# ============================================
# APPLICATION ENTRY POINT
# ============================================
if __name__ == '__main__':
    # Display login credentials
    print("\n" + "="*60)
    print("🚀 WEB BONAIRE N.V. UTILITY MANAGEMENT SYSTEM")
    print("="*60)
    print("📍 Access the system at: http://localhost:5000")
    print("\n📋 DEMO LOGIN CREDENTIALS:")
    print("-"*60)
    print("Customer Care:     maria.cc / demo123")
    print("TSP Engineer:      carlos.tsp / demo123")
    print("Finance Manager:   finance.manager / fm123")
    print("Warehouse:         luis.warehouse / demo123")
    print("Technician:        tech.bue / demo123")
    print("Customer Service:  lisa.cs / demo123")
    print("Admin/Manager:     admin / admin123")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
