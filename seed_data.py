"""
WEB Bonaire N.V. - Demo Data Seeding
Pre-populates database with realistic Bonaire utility data
"""
from models import *
from datetime import datetime, timedelta
import random

def seed_users(db):
    """Create demo users for all departments"""
    users_data = [
        # Customer Care
        {'username': 'maria.cc', 'email': 'maria@web.bonaire', 'full_name': 'Maria Nicolaas', 'department': 'CC', 'role': 'staff', 'password': 'demo123'},
        {'username': 'john.cc', 'email': 'john@web.bonaire', 'full_name': 'John Piar', 'department': 'CC', 'role': 'manager', 'password': 'demo123'},
        
        # TSP (Technical Support & Procurement)
        {'username': 'carlos.tsp', 'email': 'carlos@web.bonaire', 'full_name': 'Carlos Martina', 'department': 'TSP', 'role': 'staff', 'password': 'demo123'},
        {'username': 'elena.tsp', 'email': 'elena@web.bonaire', 'full_name': 'Elena Cecilia', 'department': 'TSP', 'role': 'manager', 'password': 'demo123'},
        
        # Finance
        {'username': 'diana.finance', 'email': 'diana@web.bonaire', 'full_name': 'Diana Jansen', 'department': 'Finance', 'role': 'staff', 'password': 'demo123'},
        {'username': 'robert.finance', 'email': 'robert@web.bonaire', 'full_name': 'Robert Emerenciana', 'department': 'Finance', 'role': 'manager', 'password': 'demo123'},
        
        # Warehouse
        {'username': 'luis.warehouse', 'email': 'luis@web.bonaire', 'full_name': 'Luis Dovale', 'department': 'Warehouse', 'role': 'staff', 'password': 'demo123'},
        
        # Business Units
        {'username': 'tech.buw', 'email': 'tech.water@web.bonaire', 'full_name': 'Pedro Santos', 'department': 'BUW', 'role': 'staff', 'password': 'demo123'},
        {'username': 'tech.bue', 'email': 'tech.electric@web.bonaire', 'full_name': 'Ana Dania', 'department': 'BUE', 'role': 'staff', 'password': 'demo123'},
        
        # Customer Service
        {'username': 'lisa.cs', 'email': 'lisa@web.bonaire', 'full_name': 'Lisa Pourier', 'department': 'CS', 'role': 'staff', 'password': 'demo123'},
        
        # Management
        {'username': 'admin', 'email': 'admin@web.bonaire', 'full_name': 'Technical Account Manager', 'department': 'Management', 'role': 'admin', 'password': 'admin123'},
        {'username': 'finance.manager', 'email': 'fm@web.bonaire', 'full_name': 'Finance Manager', 'department': 'Finance', 'role': 'manager', 'password': 'fm123'},
    ]
    
    for user_data in users_data:
        user = User(
            username=user_data['username'],
            email=user_data['email'],
            full_name=user_data['full_name'],
            department=user_data['department'],
            role=user_data['role']
        )
        user.set_password(user_data['password'])
        db.session.add(user)
    
    db.session.commit()
    print("✅ Users created")


def seed_tariffs(db):
    """Seed electricity and water tariffs (Effective August 1, 2025)"""
    
    # Electricity Tariffs
    electricity_tariffs = [
        {'connection_size': '1×25A', 'fixed_fee': 20.19, 'subsidy': 7.73, 'net_fee': 12.46, 'variable': 0.322, 'connection_fee': 1793.95},
        {'connection_size': '1×35A', 'fixed_fee': 27.99, 'subsidy': 10.84, 'net_fee': 17.15, 'variable': 0.322, 'connection_fee': 1793.95},
        {'connection_size': '3×25A', 'fixed_fee': 36.38, 'subsidy': 13.96, 'net_fee': 22.42, 'variable': 0.322, 'connection_fee': 1793.95},
        {'connection_size': '3×35A', 'fixed_fee': 50.41, 'subsidy': 19.93, 'net_fee': 30.48, 'variable': 0.322, 'connection_fee': 1793.95},
        {'connection_size': '3×50A', 'fixed_fee': 71.55, 'subsidy': 27.91, 'net_fee': 43.64, 'variable': 0.322, 'connection_fee': 1793.95},
        {'connection_size': '3×63A', 'fixed_fee': 89.69, 'subsidy': 35.16, 'net_fee': 54.53, 'variable': 0.322, 'connection_fee': 1793.95},
        {'connection_size': '3×80A', 'fixed_fee': 113.42, 'subsidy': 44.60, 'net_fee': 68.82, 'variable': 0.322, 'connection_fee': 1793.95},
        {'connection_size': '3×100A', 'fixed_fee': 141.39, 'subsidy': 55.62, 'net_fee': 85.77, 'variable': 0.322, 'connection_fee': 1793.95},
    ]
    
    for tariff_data in electricity_tariffs:
        tariff = Tariff(
            service_type='electricity',
            connection_size=tariff_data['connection_size'],
            fixed_fee_monthly=tariff_data['fixed_fee'],
            government_subsidy=tariff_data['subsidy'],
            net_fixed_fee=tariff_data['net_fee'],
            variable_rate=tariff_data['variable'],
            connection_fee=tariff_data['connection_fee'],
            reconnection_fee=40.0,
            effective_date=datetime(2025, 8, 1).date(),
            acm_approval_reference='ACM-2025-08-ELEC'
        )
        db.session.add(tariff)
    
    # Water Tariffs
    water_tariffs = [
        {'connection_size': '½"', 'fixed_fee': 42.82, 'subsidy': 42.82, 'net_fee': 0.0, 'variable': 4.055, 'connection_fee': 1221.38},
        {'connection_size': '¾"', 'fixed_fee': 61.18, 'subsidy': 0.0, 'net_fee': 61.18, 'variable': 4.055, 'connection_fee': 1221.38},
        {'connection_size': '1"', 'fixed_fee': 79.53, 'subsidy': 0.0, 'net_fee': 79.53, 'variable': 4.055, 'connection_fee': 1221.38},
        {'connection_size': '1½"', 'fixed_fee': 122.36, 'subsidy': 0.0, 'net_fee': 122.36, 'variable': 4.055, 'connection_fee': 1221.38},
        {'connection_size': '2"', 'fixed_fee': 171.29, 'subsidy': 0.0, 'net_fee': 171.29, 'variable': 4.055, 'connection_fee': 1221.38},
    ]
    
    for tariff_data in water_tariffs:
        tariff = Tariff(
            service_type='water',
            connection_size=tariff_data['connection_size'],
            fixed_fee_monthly=tariff_data['fixed_fee'],
            government_subsidy=tariff_data['subsidy'],
            net_fixed_fee=tariff_data['net_fee'],
            variable_rate=tariff_data['variable'],
            connection_fee=tariff_data['connection_fee'],
            reconnection_fee=40.0,
            effective_date=datetime(2025, 8, 1).date(),
            acm_approval_reference='ACM-2025-08-WAT'
        )
        db.session.add(tariff)
    
    db.session.commit()
    print("✅ Tariffs created")


def seed_customers_and_applications(db):
    """Create demo customers with various application scenarios"""
    
    # Get CC staff user for created_by
    cc_staff = User.query.filter_by(department='CC').first()
    
    # Scenario 1: GREEN ZONE - Residential customer (fast-track)
    customer1 = Customer(
        customer_id='2511000001',
        full_name='Juan Carlos Martina',
        id_number='BON-1985-12345',
        contact_phone='+599-717-1234',
        contact_email='juan.martina@gmail.com',
        customer_type='residential',
        status='active',
        created_by=cc_staff.id
    )
    db.session.add(customer1)
    
    address1 = CustomerAddress(
        customer_id='2511000001',
        property_type='house',
        building_type='residential',
        location_description='Kaya Grandi 45, Kralendijk',
        gps_latitude=12.1513,
        gps_longitude=-68.2774,
        ownership_status='owner',
        is_primary=True
    )
    db.session.add(address1)
    
    app1 = Application(
        application_number='APP-2511-0001',
        customer_id='2511000001',
        service_type='both',
        application_date=datetime.utcnow() - timedelta(days=5),
        status='inspection_completed',
        current_stage='engineering',
        created_by=cc_staff.id
    )
    db.session.add(app1)
    
    # Scenario 2: GRAY ZONE - Commercial property
    customer2 = Customer(
        customer_id='2511000002',
        full_name='Maria Elena Cecilia',
        id_number='BON-1990-67890',
        contact_phone='+599-717-5678',
        contact_email='elena.cecilia@bonaire.com',
        customer_type='commercial',
        status='active',
        created_by=cc_staff.id
    )
    db.session.add(customer2)
    
    address2 = CustomerAddress(
        customer_id='2511000002',
        property_type='commercial',
        building_type='retail',
        location_description='Kaya Industria 12, Hato',
        gps_latitude=12.1389,
        gps_longitude=-68.2656,
        ownership_status='owner',
        is_primary=True
    )
    db.session.add(address2)
    
    app2 = Application(
        application_number='APP-2511-0002',
        customer_id='2511000002',
        service_type='electricity',
        application_date=datetime.utcnow() - timedelta(days=8),
        status='pending_tsp_engineering',
        current_stage='engineering',
        created_by=cc_staff.id
    )
    db.session.add(app2)
    
    # Scenario 3: RED ZONE - Hotel development
    customer3 = Customer(
        customer_id='2511000003',
        full_name='Bonaire Beach Resort BV',
        id_number='KVK-BON-2025-001',
        contact_phone='+599-717-9999',
        contact_email='development@bonairesort.com',
        customer_type='commercial',
        status='active',
        created_by=cc_staff.id
    )
    db.session.add(customer3)
    
    address3 = CustomerAddress(
        customer_id='2511000003',
        property_type='commercial',
        building_type='hotel',
        location_description='Kaminda Sorobon, Lac Bay Area',
        gps_latitude=12.0775,
        gps_longitude=-68.2371,
        ownership_status='owner',
        is_primary=True
    )
    db.session.add(address3)
    
    app3 = Application(
        application_number='APP-2511-0003',
        customer_id='2511000003',
        service_type='both',
        application_date=datetime.utcnow() - timedelta(days=15),
        status='inspection_scheduled',
        current_stage='inspection',
        created_by=cc_staff.id
    )
    db.session.add(app3)
    
    # Scenario 4: Existing customer with active service
    customer4 = Customer(
        customer_id='2510000045',
        full_name='Pedro Santos Emerenciana',
        id_number='BON-1978-11111',
        contact_phone='+599-717-2222',
        contact_email='pedro.santos@live.com',
        customer_type='residential',
        status='active',
        created_by=cc_staff.id,
        registration_date=datetime.utcnow() - timedelta(days=120)
    )
    db.session.add(customer4)
    
    address4 = CustomerAddress(
        customer_id='2510000045',
        property_type='apartment',
        building_type='residential',
        location_description='Sabadeco Apartments, Unit 3B, Kralendijk',
        gps_latitude=12.1556,
        gps_longitude=-68.2812,
        ownership_status='renter',
        is_primary=True
    )
    db.session.add(address4)
    
    # Active subscriptions for customer 4
    sub1 = ServiceSubscription(
        customer_id='2510000045',
        service_type='electricity',
        subscription_date=datetime.utcnow() - timedelta(days=100),
        status='active',
        meter_number='E-2024-789456',
        connection_size='3×35A'
    )
    db.session.add(sub1)
    
    sub2 = ServiceSubscription(
        customer_id='2510000045',
        service_type='water',
        subscription_date=datetime.utcnow() - timedelta(days=100),
        status='active',
        meter_number='W-2024-123789',
        connection_size='½"'
    )
    db.session.add(sub2)
    
    db.session.commit()
    print("✅ Customers and applications created")
    
    return app1, app2, app3


def seed_inspections(db, app1, app2, app3):
    """Create inspection records for applications"""
    
    inspector = User.query.filter_by(department='TSP').first()
    
    # GREEN ZONE inspection (app1)
    inspection1 = SiteInspection(
        application_id=app1.id,
        inspection_date=datetime.utcnow() - timedelta(days=4),
        inspector_id=inspector.id,
        gps_latitude=12.1513,
        gps_longitude=-68.2774,
        zone_classification='GREEN',
        nearest_transformer_id='TR-KRA-045',
        distance_to_transformer=85.0,
        grid_capacity_available=250.0,
        access_route_description='Paved road, direct access from Kaya Grandi',
        infrastructure_notes='Existing 3-phase lines available, transformer has capacity for 3×35A connection',
        completed=True
    )
    db.session.add(inspection1)
    
    # GRAY ZONE inspection (app2)
    inspection2 = SiteInspection(
        application_id=app2.id,
        inspection_date=datetime.utcnow() - timedelta(days=7),
        inspector_id=inspector.id,
        gps_latitude=12.1389,
        gps_longitude=-68.2656,
        zone_classification='GRAY',
        nearest_transformer_id='TR-HAT-012',
        distance_to_transformer=220.0,
        grid_capacity_available=150.0,
        access_route_description='Industrial area, requires 180m cable extension',
        infrastructure_notes='Transformer at capacity, requires upgrade from 100kVA to 200kVA. Cable extension needed.',
        completed=True
    )
    db.session.add(inspection2)
    
    # RED ZONE inspection (app3) - scheduled but not yet completed
    inspection3 = SiteInspection(
        application_id=app3.id,
        inspection_date=datetime.utcnow() + timedelta(days=2),
        inspector_id=inspector.id,
        gps_latitude=12.0775,
        gps_longitude=-68.2371,
        zone_classification='RED',
        nearest_transformer_id='TR-LAC-001',
        distance_to_transformer=850.0,
        grid_capacity_available=0.0,
        access_route_description='Remote area, unpaved access road, significant distance from grid',
        infrastructure_notes='No infrastructure available. Requires new transmission line (850m), new transformer installation, government permits for nature area.',
        completed=False
    )
    db.session.add(inspection3)
    
    db.session.commit()
    print("✅ Inspections created")
    
    return inspection1, inspection2


def seed_engineering(db, app1, app2, inspection1, inspection2):
    """Create engineering records"""
    
    engineer = User.query.filter_by(department='TSP', role='staff').first()
    
    # GREEN ZONE engineering (simple)
    eng1 = Engineering(
        application_id=app1.id,
        inspection_id=inspection1.id,
        engineer_id=engineer.id,
        zone='GREEN',
        preliminary_completed=True,
        cable_length_required=85.0,
        cable_gauge='10mm²',
        transformer_upgrade_needed=False,
        estimated_labor_hours=8.0,
        preliminary_cost_estimate=1793.95 + 1221.38 + 450.0,  # Elec + Water + additional costs
        budget_aansluitkosten=1793.95 + 1221.38,
        budget_netuitbreiding=450.0,  # GREEN can have additional costs
        web_subsidy_amount=0.0,
        customer_contribution=1793.95 + 1221.38 + 450.0,
        final_completed=False
    )
    db.session.add(eng1)
    
    # GRAY ZONE engineering (complex)
    eng2 = Engineering(
        application_id=app2.id,
        inspection_id=inspection2.id,
        engineer_id=engineer.id,
        zone='GRAY',
        preliminary_completed=True,
        cable_length_required=220.0,
        cable_gauge='25mm²',
        transformer_upgrade_needed=True,
        transformer_capacity_kva=200.0,
        estimated_labor_hours=120.0,
        preliminary_cost_estimate=28500.0,
        budget_aansluitkosten=1793.95,
        budget_netuitbreiding=26706.05,  # Major infrastructure work
        web_subsidy_amount=8000.0,  # WEB may subsidize network expansion
        customer_contribution=20500.0,
        final_completed=False
    )
    db.session.add(eng2)
    
    db.session.commit()
    print("✅ Engineering records created")
    
    return eng1, eng2


def seed_quotations(db, app1, app2, eng1, eng2):
    """Create quotations with approval workflow"""
    
    finance_manager = User.query.filter_by(username='finance.manager').first()
    tech_manager = User.query.filter_by(username='admin').first()
    
    # GREEN ZONE quotation (approved and sent)
    quot1 = Quotation(
        quotation_number='QUO-2511-0001',
        application_id=app1.id,
        quotation_type='standard',
        zone='GREEN',
        connection_fee=1793.95 + 1221.38,
        additional_costs=450.0,
        supplementary_charges=0.0,
        total_amount=3465.33,
        finance_manager_approved=True,
        finance_manager_id=finance_manager.id,
        finance_approval_date=datetime.utcnow() - timedelta(days=2),
        finance_comments='Standard GREEN zone quotation approved. All tariffs verified.',
        technical_manager_approved=True,
        technical_manager_id=tech_manager.id,
        technical_approval_date=datetime.utcnow() - timedelta(days=1),
        technical_comments='Technical specs verified. Standard connection approved.',
        quotation_date=datetime.utcnow() - timedelta(days=3),
        status='sent_to_customer'
    )
    db.session.add(quot1)
    
    # GRAY ZONE quotation (pending approval)
    quot2 = Quotation(
        quotation_number='QUO-2511-0002',
        application_id=app2.id,
        quotation_type='custom',
        zone='GRAY',
        connection_fee=1793.95,
        additional_costs=0.0,
        supplementary_charges=18706.05,  # After WEB subsidy
        total_amount=20500.0,
        finance_manager_approved=False,
        technical_manager_approved=False,
        quotation_date=datetime.utcnow() - timedelta(hours=12),
        status='pending_approval'
    )
    db.session.add(quot2)
    
    db.session.commit()
    print("✅ Quotations created")
    
    return quot1


def seed_invoices(db, quot1):
    """Create invoice for approved quotation"""
    
    invoice1 = Invoice(
        invoice_number='INV-2511-0001',
        quotation_id=quot1.id,
        customer_id='2511000001',
        issue_date=datetime.utcnow() - timedelta(days=1),
        due_date=datetime.utcnow() + timedelta(days=29),
        total_amount=3465.33,
        payment_status='pending'
    )
    db.session.add(invoice1)
    
    db.session.commit()
    print("✅ Invoices created")


def seed_meters(db):
    """Create meter inventory"""
    
    # Electricity meters
    for i in range(1, 26):
        meter = MeterInventory(
            meter_serial_number=f'E-2025-{str(i).zfill(6)}',
            meter_type='electricity_three_phase',
            manufacturer='Landis+Gyr',
            model='E650',
            capacity_rating='3×100A',
            status='in_stock',
            purchase_date=datetime(2025, 1, 15).date(),
            location_in_warehouse=f'SHELF-E-{(i-1)//5 + 1}'
        )
        db.session.add(meter)
    
    # Water meters
    for i in range(1, 26):
        meter = MeterInventory(
            meter_serial_number=f'W-2025-{str(i).zfill(6)}',
            meter_type='water',
            manufacturer='Sensus',
            model='iPERL',
            capacity_rating='1/2" to 2"',
            status='in_stock',
            purchase_date=datetime(2025, 1, 15).date(),
            location_in_warehouse=f'SHELF-W-{(i-1)//5 + 1}'
        )
        db.session.add(meter)
    
    db.session.commit()
    print("✅ Meter inventory created")


def seed_all(app):
    """Run all seeding functions"""
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        print("🗄️  Database tables created")
        
        # Seed in order
        seed_users(db)
        seed_tariffs(db)
        app1, app2, app3 = seed_customers_and_applications(db)
        inspection1, inspection2 = seed_inspections(db, app1, app2, app3)
        eng1, eng2 = seed_engineering(db, app1, app2, inspection1, inspection2)
        quot1 = seed_quotations(db, app1, app2, eng1, eng2)
        seed_invoices(db, quot1)
        seed_meters(db)
        
        print("\n✨ Database seeded successfully!")
        print("\n📋 DEMO LOGIN CREDENTIALS:")
        print("="*50)
        print("Customer Care:     maria.cc / demo123")
        print("TSP Engineer:      carlos.tsp / demo123")
        print("Finance Staff:     diana.finance / demo123")
        print("Finance Manager:   finance.manager / fm123")
        print("Warehouse:         luis.warehouse / demo123")
        print("Technician (BUE):  tech.bue / demo123")
        print("Customer Service:  lisa.cs / demo123")
        print("Admin/Tech Mgr:    admin / admin123")
        print("="*50)
