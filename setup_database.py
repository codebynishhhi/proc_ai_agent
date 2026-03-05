# Script that creates all tables and inserts sample data. 
# You run it once. Without it, procurement.db is empty and your SQL agent has nothing to query.


import sqlite3
import os
import sys

# ── path setup ───────────────────────────────────────────────
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_PATH

def setup_database():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # ── TABLE 1: VENDORS ─────────────────────────────────────
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vendors (
        vendor_id       TEXT PRIMARY KEY,
        vendor_name     TEXT NOT NULL,
        category        TEXT NOT NULL,
        contact_email   TEXT,
        phone           TEXT,
        gstin           TEXT,
        payment_terms   TEXT,
        risk_tier       TEXT,
        status          TEXT DEFAULT 'active',
        onboarded_date  TEXT
    )""")

    # ── TABLE 2: PURCHASE ORDERS ─────────────────────────────
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS purchase_orders (
        po_id           TEXT PRIMARY KEY,
        vendor_id       TEXT,
        vendor_name     TEXT,
        department      TEXT,
        description     TEXT,
        amount          REAL,
        currency        TEXT DEFAULT 'INR',
        status          TEXT,
        order_date      TEXT,
        delivery_date   TEXT,
        approved_by     TEXT,
        FOREIGN KEY (vendor_id) REFERENCES vendors(vendor_id)
    )""")

    # ── TABLE 3: INVOICES ────────────────────────────────────
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS invoices (
        invoice_id      TEXT PRIMARY KEY,
        po_id           TEXT,
        vendor_id       TEXT,
        vendor_name     TEXT,
        amount          REAL,
        status          TEXT,
        invoice_date    TEXT,
        approval_date   TEXT,
        payment_date    TEXT,
        department      TEXT,
        FOREIGN KEY (po_id) REFERENCES purchase_orders(po_id)
    )""")

    # ── TABLE 4: CONTRACTS ───────────────────────────────────
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS contracts (
        contract_id         TEXT PRIMARY KEY,
        vendor_id           TEXT,
        vendor_name         TEXT,
        contract_type       TEXT,
        department          TEXT,
        contract_value      REAL,
        start_date          TEXT,
        end_date            TEXT,
        status              TEXT,
        renewal_initiated   TEXT DEFAULT 'No',
        FOREIGN KEY (vendor_id) REFERENCES vendors(vendor_id)
    )""")

    # ── SEED: VENDORS ─────────────────────────────────────────
    vendors = [
        ("VND001", "Infosys Ltd",           "IT Services",      "accounts@infosys.com",     "9800001111", "29AABCI1234A1Z5", "Net 45", "LOW",    "active", "2021-04-01"),
        ("VND002", "Tata Consultancy Svcs", "IT Services",      "vendor@tcs.com",           "9800002222", "27AAACT2727Q1ZV", "Net 45", "LOW",    "active", "2020-06-15"),
        ("VND003", "Mahindra Logistics",    "Logistics",        "ops@mahindralog.com",      "9800003333", "27AABCM5524P1Z3", "Net 30", "LOW",    "active", "2021-09-01"),
        ("VND004", "OfficeMax India",       "Office Supplies",  "sales@officemax.in",       "9800004444", "06AABCO4321B1Z1", "Net 30", "LOW",    "active", "2022-01-10"),
        ("VND005", "SecureNet Systems",     "Cybersecurity",    "billing@securenet.in",     "9800005555", "07AABCS6789C1Z4", "Net 30", "MEDIUM", "active", "2022-03-20"),
        ("VND006", "CloudPeak Technologies","Cloud Services",   "finance@cloudpeak.io",     "9800006666", "29AABCC9876D1Z2", "Net 30", "MEDIUM", "active", "2022-07-01"),
        ("VND007", "PrintPro Solutions",    "Office Supplies",  "accounts@printpro.in",     "9800007777", "33AABCP1122E1Z8", "Net 15", "LOW",    "active", "2023-01-05"),
        ("VND008", "FastMove Courier",      "Logistics",        "ops@fastmove.in",          "9800008888", "24AABCF3344F1Z6", "Net 15", "LOW",    "active", "2022-11-12"),
        ("VND009", "HR Solutions Pvt Ltd",  "HR Services",      "invoice@hrsolutions.in",   "9800009999", "06AABCH7788G1Z3", "Net 30", "MEDIUM", "active", "2021-08-20"),
        ("VND010", "Zenith Facility Mgmt",  "Facility Mgmt",    "finance@zenithfm.com",     "9800010101", "27AABCZ4455H1Z7", "Net 30", "MEDIUM", "active", "2020-12-01"),
        ("VND011", "DataVault Inc",         "Data Services",    "billing@datavault.io",     "9800011111", "29AABCD5566I1Z9", "Net 45", "HIGH",   "active", "2023-04-15"),
        ("VND012", "GreenBuild Infra",      "Facility Mgmt",    "accounts@greenbuild.in",   "9800012121", "27AABCG6677J1Z2", "Net 30", "LOW",    "active", "2022-05-10"),
        ("VND013", "Apex Travel Services",  "Travel",           "corporate@apextravel.in",  "9800013131", "07AABCA7788K1Z5", "Net 30", "LOW",    "active", "2021-10-01"),
        ("VND014", "TechBridge Consulting", "Consulting",       "finance@techbridge.in",    "9800014141", "29AABCT8899L1Z1", "Net 45", "HIGH",   "active", "2023-02-28"),
        ("VND015", "SwiftPay Fintech",      "Fintech",          "ops@swiftpay.in",          "9800015151", "06AABCS9900M1Z8", "Net 15", "HIGH",   "active", "2023-06-01"),
    ]
    cursor.executemany("INSERT OR IGNORE INTO vendors VALUES (?,?,?,?,?,?,?,?,?,?)", vendors)

    # ── SEED: PURCHASE ORDERS ────────────────────────────────
    purchase_orders = [
        ("PO2024001", "VND001", "Infosys Ltd",           "IT",         "ERP system upgrade phase 1",           4500000,  "INR", "delivered",  "2024-01-10", "2024-02-28", "Rahul Mehta"),
        ("PO2024002", "VND002", "Tata Consultancy Svcs", "IT",         "Cloud migration consulting",            3200000,  "INR", "delivered",  "2024-01-15", "2024-03-15", "Rahul Mehta"),
        ("PO2024003", "VND003", "Mahindra Logistics",    "Operations", "Q1 logistics and warehousing",          850000,   "INR", "delivered",  "2024-01-20", "2024-01-31", "Priya Singh"),
        ("PO2024004", "VND004", "OfficeMax India",       "Admin",      "Office supplies Q1 2024",               125000,   "INR", "delivered",  "2024-01-25", "2024-02-05", "Anita Sharma"),
        ("PO2024005", "VND005", "SecureNet Systems",     "IT",         "Annual security audit and pen testing", 780000,   "INR", "delivered",  "2024-02-01", "2024-03-01", "Rahul Mehta"),
        ("PO2024006", "VND006", "CloudPeak Technologies","IT",         "AWS infrastructure Q1",                 1200000,  "INR", "delivered",  "2024-02-05", "2024-02-28", "Rahul Mehta"),
        ("PO2024007", "VND001", "Infosys Ltd",           "IT",         "ERP system upgrade phase 2",            3800000,  "INR", "delivered",  "2024-03-01", "2024-04-30", "Rahul Mehta"),
        ("PO2024008", "VND008", "FastMove Courier",      "Operations", "Q1 courier and delivery services",      95000,    "INR", "delivered",  "2024-03-05", "2024-03-31", "Priya Singh"),
        ("PO2024009", "VND009", "HR Solutions Pvt Ltd",  "HR",         "Payroll processing Q1",                 320000,   "INR", "delivered",  "2024-03-10", "2024-03-31", "Kavya Nair"),
        ("PO2024010", "VND010", "Zenith Facility Mgmt",  "Admin",      "Office cleaning and maintenance Q1",    280000,   "INR", "delivered",  "2024-03-15", "2024-03-31", "Anita Sharma"),
        ("PO2024011", "VND013", "Apex Travel Services",  "HR",         "Q1 employee travel bookings",           450000,   "INR", "delivered",  "2024-04-01", "2024-06-30", "Kavya Nair"),
        ("PO2024012", "VND006", "CloudPeak Technologies","IT",         "AWS infrastructure Q2",                 1350000,  "INR", "delivered",  "2024-04-05", "2024-06-30", "Rahul Mehta"),
        ("PO2024013", "VND014", "TechBridge Consulting", "IT",         "Digital transformation advisory",       2500000,  "INR", "in_progress","2024-04-10", "2024-09-30", "Rahul Mehta"),
        ("PO2024014", "VND003", "Mahindra Logistics",    "Operations", "Q2 logistics and warehousing",          920000,   "INR", "delivered",  "2024-04-15", "2024-06-30", "Priya Singh"),
        ("PO2024015", "VND004", "OfficeMax India",       "Admin",      "Office supplies Q2 2024",               142000,   "INR", "delivered",  "2024-04-20", "2024-05-05", "Anita Sharma"),
        ("PO2024016", "VND011", "DataVault Inc",         "IT",         "Data backup and archival setup",        1800000,  "INR", "delivered",  "2024-05-01", "2024-07-31", "Rahul Mehta"),
        ("PO2024017", "VND005", "SecureNet Systems",     "IT",         "SOC monitoring Q2-Q3 2024",             650000,   "INR", "delivered",  "2024-05-10", "2024-09-30", "Rahul Mehta"),
        ("PO2024018", "VND009", "HR Solutions Pvt Ltd",  "HR",         "Payroll processing Q2",                 335000,   "INR", "delivered",  "2024-06-10", "2024-06-30", "Kavya Nair"),
        ("PO2024019", "VND001", "Infosys Ltd",           "IT",         "ERP support and maintenance H1",        2100000,  "INR", "delivered",  "2024-07-01", "2024-09-30", "Rahul Mehta"),
        ("PO2024020", "VND006", "CloudPeak Technologies","IT",         "AWS infrastructure Q3",                 1420000,  "INR", "delivered",  "2024-07-05", "2024-09-30", "Rahul Mehta"),
        ("PO2024021", "VND012", "GreenBuild Infra",      "Admin",      "Office renovation phase 1",             3500000,  "INR", "delivered",  "2024-07-10", "2024-09-30", "Anita Sharma"),
        ("PO2024022", "VND003", "Mahindra Logistics",    "Operations", "Q3 logistics and warehousing",          880000,   "INR", "delivered",  "2024-07-15", "2024-09-30", "Priya Singh"),
        ("PO2024023", "VND007", "PrintPro Solutions",    "Admin",      "Printer fleet maintenance Q3",          185000,   "INR", "delivered",  "2024-07-20", "2024-08-20", "Anita Sharma"),
        ("PO2024024", "VND002", "Tata Consultancy Svcs", "IT",         "Data warehouse implementation",         5500000,  "INR", "in_progress","2024-08-01", "2025-01-31", "Rahul Mehta"),
        ("PO2024025", "VND009", "HR Solutions Pvt Ltd",  "HR",         "Payroll processing Q3",                 340000,   "INR", "delivered",  "2024-09-10", "2024-09-30", "Kavya Nair"),
        ("PO2024026", "VND001", "Infosys Ltd",           "IT",         "ERP support and maintenance H2",        2200000,  "INR", "in_progress","2024-10-01", "2025-03-31", "Rahul Mehta"),
        ("PO2024027", "VND006", "CloudPeak Technologies","IT",         "AWS infrastructure Q4",                 1580000,  "INR", "in_progress","2024-10-05", "2024-12-31", "Rahul Mehta"),
        ("PO2024028", "VND010", "Zenith Facility Mgmt",  "Admin",      "Office cleaning Q4 2024",               295000,   "INR", "in_progress","2024-10-10", "2024-12-31", "Anita Sharma"),
        ("PO2024029", "VND013", "Apex Travel Services",  "HR",         "Q4 employee travel bookings",           520000,   "INR", "in_progress","2024-10-15", "2024-12-31", "Kavya Nair"),
        ("PO2024030", "VND015", "SwiftPay Fintech",      "Finance",    "Payment gateway integration",           2800000,  "INR", "in_progress","2024-11-01", "2025-04-30", "Vikram Joshi"),
    ]
    cursor.executemany("INSERT OR IGNORE INTO purchase_orders VALUES (?,?,?,?,?,?,?,?,?,?,?)", purchase_orders)

    # ── SEED: INVOICES ────────────────────────────────────────
    invoices = [
        ("INV2024001", "PO2024001", "VND001", "Infosys Ltd",           2250000, "paid",    "2024-02-28", "2024-03-05", "2024-03-20", "IT"),
        ("INV2024002", "PO2024001", "VND001", "Infosys Ltd",           2250000, "paid",    "2024-04-30", "2024-05-03", "2024-05-18", "IT"),
        ("INV2024003", "PO2024002", "VND002", "Tata Consultancy Svcs", 1600000, "paid",    "2024-03-15", "2024-03-18", "2024-04-02", "IT"),
        ("INV2024004", "PO2024002", "VND002", "Tata Consultancy Svcs", 1600000, "paid",    "2024-04-15", "2024-04-18", "2024-05-03", "IT"),
        ("INV2024005", "PO2024003", "VND003", "Mahindra Logistics",    850000,  "paid",    "2024-02-01", "2024-02-03", "2024-02-15", "Operations"),
        ("INV2024006", "PO2024004", "VND004", "OfficeMax India",       125000,  "paid",    "2024-02-05", "2024-02-07", "2024-02-20", "Admin"),
        ("INV2024007", "PO2024005", "VND005", "SecureNet Systems",     780000,  "paid",    "2024-03-01", "2024-03-04", "2024-03-20", "IT"),
        ("INV2024008", "PO2024006", "VND006", "CloudPeak Technologies",1200000, "paid",    "2024-03-01", "2024-03-03", "2024-03-18", "IT"),
        ("INV2024009", "PO2024007", "VND001", "Infosys Ltd",           1900000, "paid",    "2024-05-01", "2024-05-04", "2024-05-19", "IT"),
        ("INV2024010", "PO2024007", "VND001", "Infosys Ltd",           1900000, "paid",    "2024-06-01", "2024-06-04", "2024-06-19", "IT"),
        ("INV2024011", "PO2024008", "VND008", "FastMove Courier",      95000,   "paid",    "2024-04-01", "2024-04-03", "2024-04-12", "Operations"),
        ("INV2024012", "PO2024009", "VND009", "HR Solutions Pvt Ltd",  320000,  "paid",    "2024-04-01", "2024-04-03", "2024-04-15", "HR"),
        ("INV2024013", "PO2024010", "VND010", "Zenith Facility Mgmt",  280000,  "paid",    "2024-04-01", "2024-04-04", "2024-04-18", "Admin"),
        ("INV2024014", "PO2024011", "VND013", "Apex Travel Services",  225000,  "paid",    "2024-07-01", "2024-07-03", "2024-07-18", "HR"),
        ("INV2024015", "PO2024011", "VND013", "Apex Travel Services",  225000,  "paid",    "2024-10-01", "2024-10-04", "2024-10-19", "HR"),
        ("INV2024016", "PO2024012", "VND006", "CloudPeak Technologies",1350000, "paid",    "2024-07-05", "2024-07-08", "2024-07-23", "IT"),
        ("INV2024017", "PO2024014", "VND003", "Mahindra Logistics",    920000,  "paid",    "2024-07-15", "2024-07-18", "2024-08-02", "Operations"),
        ("INV2024018", "PO2024015", "VND004", "OfficeMax India",       142000,  "paid",    "2024-05-05", "2024-05-07", "2024-05-22", "Admin"),
        ("INV2024019", "PO2024016", "VND011", "DataVault Inc",         900000,  "paid",    "2024-08-01", "2024-08-05", "2024-08-20", "IT"),
        ("INV2024020", "PO2024016", "VND011", "DataVault Inc",         900000,  "paid",    "2024-10-01", "2024-10-05", "2024-10-20", "IT"),
        ("INV2024021", "PO2024017", "VND005", "SecureNet Systems",     650000,  "paid",    "2024-10-01", "2024-10-04", "2024-10-19", "IT"),
        ("INV2024022", "PO2024018", "VND009", "HR Solutions Pvt Ltd",  335000,  "paid",    "2024-07-01", "2024-07-03", "2024-07-15", "HR"),
        ("INV2024023", "PO2024019", "VND001", "Infosys Ltd",           2100000, "paid",    "2024-10-01", "2024-10-04", "2024-10-19", "IT"),
        ("INV2024024", "PO2024020", "VND006", "CloudPeak Technologies",1420000, "paid",    "2024-10-05", "2024-10-08", "2024-10-23", "IT"),
        ("INV2024025", "PO2024021", "VND012", "GreenBuild Infra",      1750000, "paid",    "2024-10-01", "2024-10-05", "2024-10-20", "Admin"),
        ("INV2024026", "PO2024021", "VND012", "GreenBuild Infra",      1750000, "pending", "2024-11-01", None,         None,         "Admin"),
        ("INV2024027", "PO2024022", "VND003", "Mahindra Logistics",    880000,  "paid",    "2024-10-15", "2024-10-18", "2024-11-02", "Operations"),
        ("INV2024028", "PO2024023", "VND007", "PrintPro Solutions",    185000,  "paid",    "2024-08-20", "2024-08-22", "2024-09-06", "Admin"),
        ("INV2024029", "PO2024025", "VND009", "HR Solutions Pvt Ltd",  340000,  "paid",    "2024-10-01", "2024-10-03", "2024-10-15", "HR"),
        ("INV2024030", "PO2024027", "VND006", "CloudPeak Technologies",790000,  "pending", "2024-11-05", None,         None,         "IT"),
        ("INV2024031", "PO2024028", "VND010", "Zenith Facility Mgmt",  295000,  "pending", "2024-11-10", None,         None,         "Admin"),
        ("INV2024032", "PO2024029", "VND013", "Apex Travel Services",  260000,  "pending", "2024-11-15", None,         None,         "HR"),
        ("INV2024033", "PO2024013", "VND014", "TechBridge Consulting", 833333,  "pending", "2024-11-01", None,         None,         "IT"),
        ("INV2024034", "PO2024030", "VND015", "SwiftPay Fintech",      700000,  "pending", "2024-11-20", None,         None,         "Finance"),
        ("INV2024035", "PO2024026", "VND001", "Infosys Ltd",           1100000, "pending", "2024-11-01", None,         None,         "IT"),
    ]
    cursor.executemany("INSERT OR IGNORE INTO invoices VALUES (?,?,?,?,?,?,?,?,?,?)", invoices)

    # ── SEED: CONTRACTS ───────────────────────────────────────
    contracts = [
        ("CON2022001", "VND001", "Infosys Ltd",           "MSA",          "IT",         15000000, "2022-04-01", "2025-03-31", "active",  "No"),
        ("CON2022002", "VND002", "Tata Consultancy Svcs", "MSA",          "IT",         12000000, "2022-06-01", "2025-05-31", "active",  "No"),
        ("CON2022003", "VND003", "Mahindra Logistics",    "Annual RC",    "Operations",  4000000, "2023-01-01", "2024-12-31", "active",  "No"),
        ("CON2022004", "VND004", "OfficeMax India",        "Blanket PO",  "Admin",        600000, "2024-01-01", "2024-12-31", "active",  "No"),
        ("CON2022005", "VND005", "SecureNet Systems",     "Annual RC",    "IT",          2500000, "2024-01-01", "2024-12-31", "active",  "No"),
        ("CON2023001", "VND006", "CloudPeak Technologies","MSA",          "IT",          8000000, "2023-01-01", "2025-12-31", "active",  "No"),
        ("CON2023002", "VND009", "HR Solutions Pvt Ltd",  "Annual RC",    "HR",          1400000, "2023-04-01", "2025-03-31", "active",  "No"),
        ("CON2023003", "VND010", "Zenith Facility Mgmt",  "Multi-year",  "Admin",        3600000, "2022-01-01", "2024-12-31", "active",  "No"),
        ("CON2023004", "VND011", "DataVault Inc",         "MSA",          "IT",          5000000, "2023-05-01", "2026-04-30", "active",  "No"),
        ("CON2023005", "VND012", "GreenBuild Infra",      "Project",      "Admin",        3500000, "2024-07-01", "2025-06-30", "active",  "No"),
        ("CON2023006", "VND013", "Apex Travel Services",  "Annual RC",    "HR",          2000000, "2024-01-01", "2024-12-31", "active",  "No"),
        ("CON2024001", "VND014", "TechBridge Consulting", "MSA",          "IT",         10000000, "2024-04-01", "2027-03-31", "active",  "No"),
        ("CON2024002", "VND015", "SwiftPay Fintech",      "Project",      "Finance",     2800000, "2024-11-01", "2025-10-31", "active",  "No"),
        ("CON2022006", "VND007", "PrintPro Solutions",    "Annual RC",    "Admin",        800000, "2024-01-01", "2024-12-31", "active",  "No"),
        ("CON2022007", "VND008", "FastMove Courier",      "Annual RC",    "Operations",   500000, "2024-01-01", "2024-12-31", "active",  "No"),
    ]
    cursor.executemany("INSERT OR IGNORE INTO contracts VALUES (?,?,?,?,?,?,?,?,?,?)", contracts)

    conn.commit()
    conn.close()
    print("✅ Database created successfully!")
    print(f"📁 Location: {DB_PATH}")
    print("\n📊 Tables seeded:")
    print("   vendors          → 15 rows")
    print("   purchase_orders  → 30 rows")
    print("   invoices         → 35 rows")
    print("   contracts        → 15 rows")

if __name__ == "__main__":
    setup_database()

    
