# ⚡ QUICK START GUIDE - WEB Bonaire N.V.

## 🚀 Get Started in 3 Steps

### **Step 1: Download & Extract**
1. Download `web_bonaire_system.zip`
2. Extract to your preferred location (e.g., Desktop)
3. Open the `web_bonaire_system` folder

### **Step 2: Launch the System**

**On Windows:**
- Double-click `START_WINDOWS.bat`

**On Mac/Linux:**
- Double-click `START_MAC.command`
- (If it doesn't open, right-click → Open With → Terminal)

### **Step 3: Login**
Browser opens automatically at http://localhost:5000

**Use these credentials:**
```
Username: admin
Password: admin123
```

---

## 🎯 Quick Test Workflow

### **1. Register New Customer** (Customer Care)
- Login: `maria.cc` / `demo123`
- Click "Register New Customer"
- Fill form with any test data
- Submit application

### **2. Inspect & Classify** (TSP)
- Login: `carlos.tsp` / `demo123`
- Click "Create Inspection" on your new application
- Select zone (GREEN/GRAY/RED)
- Fill inspection details
- Submit

### **3. Approve Quotation** (Finance Manager)
- Login: `finance.manager` / `fm123`
- View pending quotation
- Add approval comments
- Click "Approve (Finance)"

### **4. Final Approval** (Admin/Technical Manager)
- Login: `admin` / `admin123`
- View pending technical approval
- Add comments
- Click "Approve (Technical)"

### **5. Mark Payment** (Finance)
- Login: `finance.manager` / `fm123`
- Find the generated invoice
- Click "Mark Paid"

### **6. Create Work Order** (Warehouse)
- Login: `luis.warehouse` / `demo123`
- Click "Create Work Order" for paid application
- System automatically assigns meters
- Submit

### **7. Complete Installation** (Technician)
- Login: `tech.bue` / `demo123`
- Click "Complete Installation"
- Enter meter reading and notes
- Submit

### **8. Activate Service** (Customer Service)
- Login: `lisa.cs` / `demo123`
- Click "Activate Service"
- Customer is now active! ✅

---

## 📊 Pre-Loaded Demo Data

The system includes 3 pre-configured applications you can test immediately:

**Application APP-2511-0001** (GREEN Zone)
- Customer: Juan Carlos Martina
- Status: Ready for quotation
- Fast-track 10-day timeline

**Application APP-2511-0002** (GRAY Zone)
- Customer: Maria Elena Cecilia
- Status: Engineering in progress
- Requires transformer upgrade

**Application APP-2511-0003** (RED Zone)
- Customer: Bonaire Beach Resort
- Status: Inspection scheduled
- Major infrastructure needed

---

## 🔐 All Login Credentials

| Role | Username | Password |
|------|----------|----------|
| **Customer Care** | maria.cc | demo123 |
| **TSP Engineer** | carlos.tsp | demo123 |
| **Finance Staff** | diana.finance | demo123 |
| **Finance Manager** | finance.manager | fm123 |
| **Warehouse** | luis.warehouse | demo123 |
| **Technician** | tech.bue | demo123 |
| **Customer Service** | lisa.cs | demo123 |
| **Admin** | admin | admin123 |

---

## 💡 Key Features to Explore

### **Manager Dashboard**
- Login as `admin` / `admin123`
- See 2-stage approval workflow
- Monitor budget alerts
- Track active projects

### **Tariffs Page**
- Click "Tariffs" in navigation
- View all electricity & water rates
- See government subsidies
- ACM-approved rates (Aug 2025)

### **Application Tracking**
- View any application
- See complete workflow progress
- 7-stage visual tracker
- All details in one page

### **Meter Assignment**
- Warehouse automatically assigns meters
- Linked to customer ID (not location)
- Full inventory tracking
- 25 electric + 25 water meters available

---

## 🛠️ Troubleshooting

### **System Won't Start?**
1. Ensure Python 3.8+ is installed
2. Run manually: `python app.py` (or `python3 app.py` on Mac)
3. Check if port 5000 is available

### **Database Issues?**
- Delete `web_bonaire.db` file
- Restart system (auto-creates new database)

### **Forgot Password?**
- Use any credentials from table above
- Or reset database to restore demo users

---

## 📞 Need Help?

**Check the Full README:**
Open `README.md` for complete documentation

**Common Questions:**

**Q: Can I add my own users?**
A: Yes! Modify `seed_data.py` or use the system to register

**Q: Is this production-ready?**
A: This is a **demo system** with pre-configured data

**Q: Can I reset the demo data?**
A: Yes! Delete `web_bonaire.db` and restart

**Q: How do I stop the server?**
A: Press `CTRL+C` in the terminal window

---

**🎉 Enjoy exploring the WEB Bonaire N.V. system!**

For detailed workflow explanations, see README.md
