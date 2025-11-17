"""
WEB Bonaire N.V. - Database Models
Complete 7-database architecture with relationships
"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# ============================================
# USER & AUTHENTICATION
# ============================================
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    department = db.Column(db.String(50), nullable=False)  # CC, TSP, Finance, Warehouse, BUW, BUE, BUWW, CS, Management
    role = db.Column(db.String(50), nullable=False)  # staff, manager, admin
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


# ============================================
# 1. CUSTOMER DATABASE (CRM100 Series)
# ============================================
class Customer(db.Model):
    __tablename__ = 'customers'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.String(10), unique=True, nullable=False, index=True)  # YYMM + 6 digits
    full_name = db.Column(db.String(150), nullable=False)
    id_number = db.Column(db.String(50), nullable=False)  # National ID or passport
    contact_phone = db.Column(db.String(20), nullable=False)
    contact_email = db.Column(db.String(120))
    registration_date = db.Column(db.DateTime, default=datetime.utcnow)
    customer_type = db.Column(db.String(30))  # residential, commercial, industrial
    status = db.Column(db.String(20), default='active')  # active, inactive, suspended
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Relationships
    addresses = db.relationship('CustomerAddress', backref='customer', lazy=True)
    subscriptions = db.relationship('ServiceSubscription', backref='customer', lazy=True)
    applications = db.relationship('Application', backref='customer', lazy=True)


class CustomerAddress(db.Model):
    __tablename__ = 'customer_addresses'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.String(10), db.ForeignKey('customers.customer_id'), nullable=False)
    property_type = db.Column(db.String(30))  # house, apartment, commercial
    building_type = db.Column(db.String(30))  # residential, hotel, retail, utility
    location_description = db.Column(db.Text, nullable=False)  # Text-based address
    gps_latitude = db.Column(db.Float)
    gps_longitude = db.Column(db.Float)
    ownership_status = db.Column(db.String(20))  # owner, renter
    is_primary = db.Column(db.Boolean, default=True)


class ServiceSubscription(db.Model):
    __tablename__ = 'service_subscriptions'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.String(10), db.ForeignKey('customers.customer_id'), nullable=False)
    service_type = db.Column(db.String(20), nullable=False)  # electricity, water, wastewater
    subscription_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')  # pending, active, disconnected
    meter_number = db.Column(db.String(50))
    connection_size = db.Column(db.String(20))  # 1x25A, 3x35A, 1/2", etc.


class Application(db.Model):
    __tablename__ = 'applications'
    
    id = db.Column(db.Integer, primary_key=True)
    application_number = db.Column(db.String(20), unique=True, nullable=False)
    customer_id = db.Column(db.String(10), db.ForeignKey('customers.customer_id'), nullable=False)
    service_type = db.Column(db.String(20), nullable=False)  # electricity, water, both
    application_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(30), default='submitted')  # submitted, inspection_scheduled, etc.
    current_stage = db.Column(db.String(30), default='registration')  # registration, inspection, engineering, etc.
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Relationships
    inspection = db.relationship('SiteInspection', backref='application', uselist=False)
    engineering = db.relationship('Engineering', backref='application', uselist=False)
    quotation = db.relationship('Quotation', backref='application', uselist=False)


# ============================================
# 2. INSPECTION DATABASE
# ============================================
class SiteInspection(db.Model):
    __tablename__ = 'site_inspections'
    
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=False)
    inspection_date = db.Column(db.DateTime, nullable=False)
    inspector_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    gps_latitude = db.Column(db.Float)
    gps_longitude = db.Column(db.Float)
    zone_classification = db.Column(db.String(10), nullable=False)  # GREEN, GRAY, RED
    nearest_transformer_id = db.Column(db.String(50))
    distance_to_transformer = db.Column(db.Float)  # meters
    grid_capacity_available = db.Column(db.Float)  # kVA or m³/day
    access_route_description = db.Column(db.Text)
    infrastructure_notes = db.Column(db.Text)
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class ZoneHistory(db.Model):
    __tablename__ = 'zone_history'
    
    id = db.Column(db.Integer, primary_key=True)
    address_id = db.Column(db.Integer, db.ForeignKey('customer_addresses.id'), nullable=False)
    previous_zone = db.Column(db.String(10))
    new_zone = db.Column(db.String(10), nullable=False)
    changed_by_inspector = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    change_date = db.Column(db.DateTime, default=datetime.utcnow)
    reason = db.Column(db.Text)
    infrastructure_improvement = db.Column(db.Text)


# ============================================
# 3. ENGINEERING DATABASE
# ============================================
class Engineering(db.Model):
    __tablename__ = 'engineering'
    
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=False)
    inspection_id = db.Column(db.Integer, db.ForeignKey('site_inspections.id'), nullable=False)
    engineer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    zone = db.Column(db.String(10), nullable=False)  # GREEN, GRAY, RED
    
    # Preliminary Engineering (before payment)
    preliminary_completed = db.Column(db.Boolean, default=False)
    cable_length_required = db.Column(db.Float)  # meters
    cable_gauge = db.Column(db.String(20))
    transformer_upgrade_needed = db.Column(db.Boolean, default=False)
    transformer_capacity_kva = db.Column(db.Float)
    estimated_labor_hours = db.Column(db.Float)
    preliminary_cost_estimate = db.Column(db.Float)
    
    # Budget Split
    budget_aansluitkosten = db.Column(db.Float)  # Connection costs (100% customer)
    budget_netuitbreiding = db.Column(db.Float)  # Network expansion (may have WEB subsidy)
    web_subsidy_amount = db.Column(db.Float, default=0.0)
    customer_contribution = db.Column(db.Float)
    
    # Final Engineering (after payment)
    final_completed = db.Column(db.Boolean, default=False)
    technical_drawings_url = db.Column(db.String(255))
    material_specifications = db.Column(db.Text)  # JSON
    government_permits_required = db.Column(db.Text)  # JSON
    permit_status = db.Column(db.String(30))
    final_timeline_estimate = db.Column(db.Integer)  # days
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class WorkBreakdownItem(db.Model):
    __tablename__ = 'work_breakdown_items'
    
    id = db.Column(db.Integer, primary_key=True)
    engineering_id = db.Column(db.Integer, db.ForeignKey('engineering.id'), nullable=False)
    work_description = db.Column(db.String(255), nullable=False)
    web_cost = db.Column(db.Float, nullable=False)
    customer_can_perform = db.Column(db.Boolean, default=False)
    customer_selected = db.Column(db.Boolean, default=False)
    quality_standard_reference = db.Column(db.String(100))
    assigned_project_leader = db.Column(db.Integer, db.ForeignKey('users.id'))


class SelfExcavationInspection(db.Model):
    __tablename__ = 'self_excavation_inspections'
    
    id = db.Column(db.Integer, primary_key=True)
    work_item_id = db.Column(db.Integer, db.ForeignKey('work_breakdown_items.id'), nullable=False)
    inspector_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    inspection_date = db.Column(db.DateTime, default=datetime.utcnow)
    quality_rating = db.Column(db.String(10))  # pass, fail
    deficiency_notes = db.Column(db.Text)
    remediation_required = db.Column(db.Boolean, default=False)


# ============================================
# 4. FINANCE DATABASE
# ============================================
class Tariff(db.Model):
    __tablename__ = 'tariffs'
    
    id = db.Column(db.Integer, primary_key=True)
    service_type = db.Column(db.String(20), nullable=False)  # electricity, water
    connection_size = db.Column(db.String(20), nullable=False)  # 1x25A, 3x35A, 1/2", etc.
    fixed_fee_monthly = db.Column(db.Float, nullable=False)
    government_subsidy = db.Column(db.Float, default=0.0)
    net_fixed_fee = db.Column(db.Float, nullable=False)
    variable_rate = db.Column(db.Float, nullable=False)  # per kWh or m³
    connection_fee = db.Column(db.Float, nullable=False)
    reconnection_fee = db.Column(db.Float, default=40.0)
    effective_date = db.Column(db.Date, nullable=False)
    acm_approval_reference = db.Column(db.String(100))


class Quotation(db.Model):
    __tablename__ = 'quotations'
    
    id = db.Column(db.Integer, primary_key=True)
    quotation_number = db.Column(db.String(20), unique=True, nullable=False)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=False)
    quotation_type = db.Column(db.String(20), nullable=False)  # standard, custom
    zone = db.Column(db.String(10), nullable=False)  # GREEN, GRAY, RED
    
    # Costs
    connection_fee = db.Column(db.Float, nullable=False)
    additional_costs = db.Column(db.Float, default=0.0)  # GREEN zone can have additional costs
    supplementary_charges = db.Column(db.Float, default=0.0)  # GRAY/RED zone charges
    total_amount = db.Column(db.Float, nullable=False)
    
    # Approval Workflow
    finance_manager_approved = db.Column(db.Boolean, default=False)
    finance_manager_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    finance_approval_date = db.Column(db.DateTime)
    finance_comments = db.Column(db.Text)
    
    technical_manager_approved = db.Column(db.Boolean, default=False)
    technical_manager_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    technical_approval_date = db.Column(db.DateTime)
    technical_comments = db.Column(db.Text)
    
    # Status
    quotation_date = db.Column(db.DateTime, default=datetime.utcnow)
    validity_period = db.Column(db.Integer, default=30)  # days
    status = db.Column(db.String(20), default='pending_approval')  # pending_approval, approved, sent_to_customer, accepted, rejected
    customer_accepted_date = db.Column(db.DateTime)
    
    # Relationships
    invoice = db.relationship('Invoice', backref='quotation', uselist=False, overlaps="invoices,quotation_rel")


class Invoice(db.Model):
    __tablename__ = 'invoices'
    
    id = db.Column(db.Integer, primary_key=True)
    invoice_number = db.Column(db.String(20), unique=True, nullable=False)
    quotation_id = db.Column(db.Integer, db.ForeignKey('quotations.id'), nullable=False)
    customer_id = db.Column(db.String(10), db.ForeignKey('customers.customer_id'), nullable=False)
    issue_date = db.Column(db.DateTime, default=datetime.utcnow)
    due_date = db.Column(db.DateTime, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    payment_status = db.Column(db.String(20), default='pending')  # pending, paid, overdue
    payment_date = db.Column(db.DateTime)
    payment_method = db.Column(db.String(30))
    
    # Relationships
    customer = db.relationship('Customer', foreign_keys=[customer_id], backref='invoices', lazy=True)
    quotation_rel = db.relationship('Quotation', foreign_keys=[quotation_id], backref='invoices', lazy=True, overlaps="invoice,quotation")


class ProjectBudget(db.Model):
    __tablename__ = 'project_budgets'
    
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=False)
    allocated_amount = db.Column(db.Float, nullable=False)
    spent_amount = db.Column(db.Float, default=0.0)
    remaining_amount = db.Column(db.Float, nullable=False)
    threshold_alert_percentage = db.Column(db.Float, default=90.0)  # Alert at 90%
    status = db.Column(db.String(20), default='active')  # active, exhausted, reallocated


class BudgetReallocation(db.Model):
    __tablename__ = 'budget_reallocations'
    
    id = db.Column(db.Integer, primary_key=True)
    source_project_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=False)
    destination_project_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    approved_by_management = db.Column(db.Integer, db.ForeignKey('users.id'))
    approved_by_finance = db.Column(db.Integer, db.ForeignKey('users.id'))
    reallocation_date = db.Column(db.DateTime, default=datetime.utcnow)
    reason = db.Column(db.Text)


# ============================================
# 5. WAREHOUSE DATABASE (MTR103/104)
# ============================================
class MeterInventory(db.Model):
    __tablename__ = 'meter_inventory'
    
    id = db.Column(db.Integer, primary_key=True)
    meter_serial_number = db.Column(db.String(50), unique=True, nullable=False)
    meter_type = db.Column(db.String(50), nullable=False)  # electricity_single_phase, electricity_three_phase, water, wastewater
    manufacturer = db.Column(db.String(100))
    model = db.Column(db.String(100))
    capacity_rating = db.Column(db.String(30))
    status = db.Column(db.String(20), default='in_stock')  # in_stock, assigned, installed, retired
    purchase_date = db.Column(db.Date)
    location_in_warehouse = db.Column(db.String(50))


class MeterAssignment(db.Model):
    __tablename__ = 'meter_assignments'
    
    id = db.Column(db.Integer, primary_key=True)
    meter_id = db.Column(db.Integer, db.ForeignKey('meter_inventory.id'), nullable=False)
    customer_id = db.Column(db.String(10), db.ForeignKey('customers.customer_id'), nullable=False)
    work_order_id = db.Column(db.Integer, db.ForeignKey('work_orders.id'), nullable=False)
    assigned_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assignment_date = db.Column(db.DateTime, default=datetime.utcnow)
    service_type = db.Column(db.String(20), nullable=False)  # electricity, water
    
    # Relationships
    customer = db.relationship('Customer', foreign_keys=[customer_id], backref='meter_assignments', lazy=True)
    meter = db.relationship('MeterInventory', foreign_keys=[meter_id], backref='assignments', lazy=True)
    assigned_by_user = db.relationship('User', foreign_keys=[assigned_by], backref='meter_assignments', lazy=True)


class WorkOrder(db.Model):
    __tablename__ = 'work_orders'
    
    id = db.Column(db.Integer, primary_key=True)
    work_order_number = db.Column(db.String(20), unique=True, nullable=False)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'), nullable=False)
    customer_id = db.Column(db.String(10), db.ForeignKey('customers.customer_id'), nullable=False)
    engineering_id = db.Column(db.Integer, db.ForeignKey('engineering.id'), nullable=False)
    connection_address = db.Column(db.Text, nullable=False)
    work_scope_description = db.Column(db.Text, nullable=False)
    assigned_business_unit = db.Column(db.String(10), nullable=False)  # BUW, BUE, BUWW
    status = db.Column(db.String(20), default='pending')  # pending, in_progress, completed
    creation_date = db.Column(db.DateTime, default=datetime.utcnow)
    scheduled_date = db.Column(db.DateTime)
    
    # Relationships
    customer = db.relationship('Customer', foreign_keys=[customer_id], backref='work_orders', lazy=True)
    application_rel = db.relationship('Application', foreign_keys=[application_id], backref='work_orders', lazy=True)
    engineering_rel = db.relationship('Engineering', foreign_keys=[engineering_id], backref='work_orders', lazy=True)
    meter_assignments = db.relationship('MeterAssignment', backref='work_order', lazy=True)
    installations = db.relationship('Installation', backref='work_order', lazy=True)


class MaterialIssue(db.Model):
    __tablename__ = 'material_issues'
    
    id = db.Column(db.Integer, primary_key=True)
    work_order_id = db.Column(db.Integer, db.ForeignKey('work_orders.id'), nullable=False)
    material_description = db.Column(db.String(255), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    issued_to = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # Technician
    issue_date = db.Column(db.DateTime, default=datetime.utcnow)


# ============================================
# 6. BUSINESS UNIT DATABASE (BUW/BUE/BUWW)
# ============================================
class Installation(db.Model):
    __tablename__ = 'installations'
    
    id = db.Column(db.Integer, primary_key=True)
    work_order_id = db.Column(db.Integer, db.ForeignKey('work_orders.id'), nullable=False)
    customer_id = db.Column(db.String(10), db.ForeignKey('customers.customer_id'), nullable=False)
    meter_serial_number = db.Column(db.String(50), nullable=False)
    business_unit = db.Column(db.String(10), nullable=False)  # BUW, BUE, BUWW
    installation_date = db.Column(db.DateTime)
    technician_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    start_time = db.Column(db.DateTime)
    completion_time = db.Column(db.DateTime)
    initial_meter_reading = db.Column(db.Float)
    test_results = db.Column(db.Text)  # JSON - voltage/pressure tests
    status = db.Column(db.String(30), default='scheduled')  # scheduled, in_progress, completed, requires_followup
    completion_notes = db.Column(db.Text)
    
    # Relationships
    customer = db.relationship('Customer', foreign_keys=[customer_id], backref='installations', lazy=True)
    technician = db.relationship('User', foreign_keys=[technician_id], backref='installations', lazy=True)


# ============================================
# 7. CUSTOMER SERVICE DATABASE
# ============================================
class ServiceActivation(db.Model):
    __tablename__ = 'service_activations'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.String(10), db.ForeignKey('customers.customer_id'), nullable=False)
    installation_id = db.Column(db.Integer, db.ForeignKey('installations.id'), nullable=False)
    service_type = db.Column(db.String(20), nullable=False)  # electricity, water
    activation_date = db.Column(db.DateTime, default=datetime.utcnow)
    billing_start_date = db.Column(db.DateTime, nullable=False)
    activated_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    navision_sync_status = db.Column(db.String(20), default='pending')  # pending, synced, failed
    navision_account_number = db.Column(db.String(50))
    
    # Relationships
    customer = db.relationship('Customer', foreign_keys=[customer_id], backref='service_activations', lazy=True)
    installation_rel = db.relationship('Installation', foreign_keys=[installation_id], backref='service_activations', lazy=True)
    activated_by_user = db.relationship('User', foreign_keys=[activated_by], backref='service_activations', lazy=True)


class CustomerPortalAccess(db.Model):
    __tablename__ = 'customer_portal_access'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.String(10), db.ForeignKey('customers.customer_id'), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    portal_url = db.Column(db.String(255), default='MijnAansluiting.nl')
    activation_date = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    features_enabled = db.Column(db.Text)  # JSON


class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.String(10), db.ForeignKey('customers.customer_id'), nullable=False)
    notification_type = db.Column(db.String(30), nullable=False)  # activation, invoice, payment_reminder, service_alert
    message_content = db.Column(db.Text, nullable=False)
    sent_date = db.Column(db.DateTime, default=datetime.utcnow)
    delivery_method = db.Column(db.String(20))  # email, SMS, portal
    read_status = db.Column(db.Boolean, default=False)


# ============================================
# BULK APPLICATION MANAGEMENT
# ============================================
class BulkApplication(db.Model):
    __tablename__ = 'bulk_applications'
    
    id = db.Column(db.Integer, primary_key=True)
    bulk_number = db.Column(db.String(20), unique=True, nullable=False)
    submitted_by_customer_id = db.Column(db.String(10), db.ForeignKey('customers.customer_id'), nullable=False)
    total_connections_requested = db.Column(db.Integer, nullable=False)
    submission_date = db.Column(db.DateTime, default=datetime.utcnow)
    volume_discount_percentage = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='pending')
    
    # Relationships
    items = db.relationship('BulkConnectionItem', backref='bulk_application', lazy=True)


class BulkConnectionItem(db.Model):
    __tablename__ = 'bulk_connection_items'
    
    id = db.Column(db.Integer, primary_key=True)
    bulk_id = db.Column(db.Integer, db.ForeignKey('bulk_applications.id'), nullable=False)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id'))
    address = db.Column(db.Text, nullable=False)
    service_type = db.Column(db.String(20), nullable=False)
    installation_phase = db.Column(db.Integer, default=1)  # For phased installations
    scheduled_install_date = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='pending')


# ============================================
# ACTIVITY LOGGING & AUDIT TRAIL
# ============================================
class ActivityLog(db.Model):
    """Track all user actions for audit trail"""
    __tablename__ = 'activity_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    user_name = db.Column(db.String(150))  # Cache name for deleted users
    customer_id = db.Column(db.String(10), db.ForeignKey('customers.customer_id'), nullable=True)
    action_type = db.Column(db.String(50), nullable=False, index=True)  # create, update, delete, approve, reject
    entity_type = db.Column(db.String(50), nullable=False, index=True)  # customer, application, invoice, etc.
    entity_id = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    old_value = db.Column(db.Text)  # JSON of old values
    new_value = db.Column(db.Text)  # JSON of new values
    ip_address = db.Column(db.String(45))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = db.relationship('User', foreign_keys=[user_id], backref='activity_logs', lazy=True)
    
    def __repr__(self):
        return f'<ActivityLog {self.user_name} {self.action_type} {self.entity_type}>'


class SystemNotification(db.Model):
    """System-wide notifications for users"""
    __tablename__ = 'system_notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(30), default='info')  # info, warning, success, error
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    read_at = db.Column(db.DateTime)
    
    # Relationships
    user = db.relationship('User', foreign_keys=[user_id], backref='notifications', lazy=True)
