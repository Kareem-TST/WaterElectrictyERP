# 🌊⚡ WEB Bonaire N.V. - Utility Management System

Complete digital transformation system for Water and Energy Company Bonaire.

## 📋 System Overview

This is a **full-stack Python web application** implementing the complete 7-stage workflow for utility connection management:

1. **Customer Registration** (Customer Care)
2. **Site Inspection & Zone Classification** (TSP)
3. **Engineering & Quotation** (TSP/Finance)
4. **Finance & Payment Processing** (Finance)
5. **Work Order & Meter Assignment** (Warehouse)
6. **Physical Installation** (Business Units)
7. **Service Activation** (Customer Service)

## 🏗️ Technical Architecture

### **Technology Stack:**
- **Backend:** Flask (Python web framework)
- **Database:** SQLite (embedded, no installation needed)
- **ORM:** SQLAlchemy
- **Frontend:** Bootstrap 5 + Jinja2 templates
- **Authentication:** Flask-Login

### **Database Architecture:**
- 7 interconnected databases with complete schema
- Unified customer ID system (YYMM + 6 digits)
- Zone-based workflow routing (GREEN/GRAY/RED)
- 2-stage approval workflow (Finance → Technical)
- Meter assignment tracking
- Budget management and reallocation

## 🚀 Quick Start

### **Windows:**
1. Double-click `START_WINDOWS.bat`
2. System will auto-install dependencies and launch
3. Browser opens at http://localhost:5000

### **Mac/Linux:**
1. Double-click `START_MAC.command` (or run `./START_MAC.command` in terminal)
2. System will auto-install dependencies and launch
3. Browser opens at http://localhost:5000

## 🔐 Demo Login Credentials

| Department | Username | Password | Role |
|-----------|----------|----------|------|
| **Customer Care** | maria.cc | demo123 | Staff |
| **TSP Engineer** | carlos.tsp | demo123 | Staff |
| **Finance Manager** | finance.manager | fm123 | Manager |
| **Warehouse** | luis.warehouse | demo123 | Staff |
| **Technician (BUE)** | tech.bue | demo123 | Staff |
| **Customer Service** | lisa.cs | demo123 | Staff |
| **Admin** | admin | admin123 | Admin |

## 📊 Pre-Loaded Demo Data

The system comes with realistic demo data:

### **Customers:**
- **Customer 2511000001** - Juan Carlos Martina (Residential, GREEN zone)
- **Customer 2511000002** - Maria Elena Cecilia (Commercial, GRAY zone)
- **Customer 2511000003** - Bonaire Beach Resort BV (Hotel, RED zone)
- **Customer 2510000045** - Pedro Santos (Active services)

### **Applications:**
- GREEN zone application (ready for quotation)
- GRAY zone application (pending engineering)
- RED zone application (inspection scheduled)

### **Tariffs:**
- Complete electricity tariffs (effective Aug 2025)
- Complete water tariffs (effective Aug 2025)
- Government subsidies applied

### **Inventory:**
- 25 electricity meters (in stock)
- 25 water meters (in stock)

## 🎯 Key Features

### **Unified Customer ID System**
- Format: YYMM + 6-digit sequence
- Example: 2511000001 (Nov 2025, customer #1)
- Enables temporal analytics and growth forecasting

### **Zone Classification Workflow**
- **🟢 GREEN:** Existing infrastructure, 10 days timeline
- **⚫ GRAY:** Minor upgrades needed, 2-6 months
- **🔴 RED:** Major infrastructure, 6+ months

### **2-Stage Approval Process**
1. Finance Manager approves budget
2. Technical Manager approves specifications
3. Both required before quotation sent to customer

### **Automatic Meter Assignment**
- Warehouse assigns meters during work order creation
- Meters linked to customer ID (not location)
- Full inventory tracking

### **Budget Management**
- Split between Connection Costs and Network Expansion
- WEB subsidy calculation
- Budget overrun alerts
- Reallocation workflow

## 📁 File Structure

```
web_bonaire_system/
│
├── app.py                    # Main Flask application
├── models.py                 # Database models (all 7 databases)
├── seed_data.py              # Demo data seeding
├── requirements.txt          # Python dependencies
│
├── START_WINDOWS.bat         # Windows launcher
├── START_MAC.command         # Mac/Linux launcher
│
├── templates/                # HTML templates
│   ├── base.html            # Base template
│   ├── index.html           # Landing page
│   ├── login.html           # Login page
│   ├── cc_dashboard.html    # Customer Care dashboard
│   ├── tsp_dashboard.html   # TSP dashboard
│   ├── manager_dashboard.html # Manager dashboard
│   ├── finance_dashboard.html
│   ├── warehouse_dashboard.html
│   ├── bu_dashboard.html
│   ├── cs_dashboard.html
│   └── ... (other templates)
│
├── static/                   # Static files (CSS/JS)
│   ├── css/
│   └── js/
│
└── web_bonaire.db           # SQLite database (auto-created)
```

## 🔧 Manual Installation (Optional)

If launch scripts don't work, manual setup:

```bash
# Install dependencies
pip install -r requirements.txt

# Run application
python app.py
```

Access at http://localhost:5000

## 💡 Usage Tips

### **Testing Complete Workflow:**

1. **Login as Customer Care** (maria.cc / demo123)
   - Register new customer
   - View application status

2. **Login as TSP** (carlos.tsp / demo123)
   - Create inspection and classify zone
   - Generate engineering quotation

3. **Login as Finance Manager** (finance.manager / fm123)
   - Approve quotation (finance)

4. **Login as Admin** (admin / admin123)
   - Approve quotation (technical)

5. **Login as Finance** (diana.finance / demo123)
   - Mark invoice as paid

6. **Login as Warehouse** (luis.warehouse / demo123)
   - Create work order
   - Assign meters

7. **Login as Technician** (tech.bue / demo123)
   - Complete installation

8. **Login as Customer Service** (lisa.cs / demo123)
   - Activate service

## 📈 System Statistics

- **Total Database Tables:** 30+
- **Supported Tariffs:** 14 electricity + 6 water
- **Workflow Stages:** 7
- **Department Views:** 7
- **User Roles:** 3 (staff, manager, admin)
- **Pre-seeded Users:** 12
- **Demo Customers:** 4
- **Demo Applications:** 3

## 🌍 Bonaire Context

- **Population:** ~27,000 customers
- **Building Height Limit:** 4 floors maximum
- **Address System:** Text-based (no zip codes)
- **Meter Access:** Open (not locked)
- **Water Loss:** 13% (excellent for islands)
- **Services:** Post-paid and Pre-paid (Pagabon)

## 🔒 Security Features

- Password hashing (Werkzeug)
- Role-based access control
- Department-specific views
- Session management
- Approval audit trails

## 🐛 Troubleshooting

### **Port 5000 Already in Use:**
```bash
# Kill process on port 5000 (Mac/Linux)
lsof -ti:5000 | xargs kill -9

# Or change port in app.py
app.run(port=5001)
```

### **Database Errors:**
```bash
# Reset database
rm web_bonaire.db
# Restart application (will auto-seed)
```

### **Missing Dependencies:**
```bash
pip install -r requirements.txt --force-reinstall
```

## 📝 License

Demo system for WEB Bonaire N.V. internal use.

## 👥 Support

For questions or issues, contact the system administrator.

---

**Built with ❤️ for WEB Bonaire N.V. - Empowering Bonaire with sustainable utilities**

🌊 Water • ⚡ Electricity • 🌱 Sustainability
