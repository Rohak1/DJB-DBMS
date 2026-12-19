"""
database.py
-----------
All the MySQL work for the Delhi Jal Board project lives in this file.
app.py only calls these functions, so the SQL stays in one place.
"""

import datetime
import decimal
import os

import mysql.connector

# ---------------------------------------------------------------
# CHANGE THE PASSWORD BELOW to the one you set while installing MySQL
# ---------------------------------------------------------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "password",
    "database": "delhi_jal_board",
}

# Path of the SQL script that creates the tables and sample data
SQL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "database", "delhi_jal_board.sql")

# Simple tariff used to calculate bills (fictional, for the project only)
FIXED_CHARGE = 100
RATE_PER_KL = {"Domestic": 12, "Commercial": 35, "Industrial": 50}


# ===============================================================
# First-time set-up
# ===============================================================

def setup_database():
    """Create the database, tables and sample data if they do not exist yet.

    If the 'consumers' table is already there, nothing is changed,
    so your existing records are safe.
    """
    config = dict(DB_CONFIG)
    database_name = config.pop("database")

    conn = mysql.connector.connect(**config)      # connect without choosing a database
    cursor = conn.cursor()
    try:
        cursor.execute("CREATE DATABASE IF NOT EXISTS " + database_name)
        cursor.execute("USE " + database_name)
        cursor.execute("SHOW TABLES LIKE 'consumers'")
        if cursor.fetchone() is not None:
            return False                           # already set up

        print("Setting up the database for the first time...")
        with open(SQL_FILE, encoding="utf-8") as f:
            lines = f.readlines()
        # remove comment lines and comments at the end of a line
        script = "".join(line.split("--")[0] + "\n" for line in lines)
        for statement in script.split(";"):
            if statement.strip():
                cursor.execute(statement)
        conn.commit()
        print("Database created with sample data.")
        return True
    finally:
        cursor.close()
        conn.close()


# ===============================================================
# Basic helper functions
# ===============================================================

def get_connection():
    """Open a new connection to the MySQL database."""
    return mysql.connector.connect(**DB_CONFIG)


def clean_row(row):
    """Convert dates and decimals to plain text/numbers so Flask can send them as JSON."""
    for key, value in row.items():
        if isinstance(value, (datetime.date, datetime.datetime)):
            row[key] = value.isoformat()[:10]
        elif isinstance(value, decimal.Decimal):
            row[key] = float(value)
    return row


def fetch_all(query, params=()):
    """Run a SELECT query and return all rows as a list of dictionaries."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params)
        return [clean_row(row) for row in cursor.fetchall()]
    finally:
        cursor.close()
        conn.close()


def fetch_one(query, params=()):
    """Run a SELECT query and return only the first row (or None)."""
    rows = fetch_all(query, params)
    if rows:
        return rows[0]
    return None


def execute(query, params=()):
    """Run an INSERT / UPDATE / DELETE query. Returns the new id for inserts."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query, params)
        conn.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        conn.close()


def mark_overdue_bills():
    """Any pending bill whose due date has passed becomes 'Overdue'."""
    execute("UPDATE bills SET payment_status = 'Overdue' "
            "WHERE payment_status = 'Pending' AND due_date < CURDATE()")


def to_id(text):
    """Return the text as an integer if it is a number, otherwise -1 (matches nothing)."""
    text = str(text).strip()
    if text.isdigit():
        return int(text)
    return -1


# ===============================================================
# Consumers
# ===============================================================

def get_consumers(search="", locality="", status="", conn_type=""):
    query = ("SELECT c.*, "
             "(SELECT meter_number FROM water_connections w "
             " WHERE w.consumer_id = c.consumer_id LIMIT 1) AS meter_number "
             "FROM consumers c WHERE 1 = 1")
    params = []
    if search:
        query += (" AND (c.consumer_id = %s OR c.full_name LIKE %s "
                  "OR c.locality LIKE %s OR c.contact_number LIKE %s)")
        like = "%" + search + "%"
        params += [to_id(search), like, like, like]
    if locality:
        query += " AND c.locality = %s"
        params.append(locality)
    if status:
        query += " AND c.connection_status = %s"
        params.append(status)
    if conn_type:
        query += " AND c.connection_type = %s"
        params.append(conn_type)
    query += " ORDER BY c.consumer_id"
    return fetch_all(query, params)


def get_consumer(consumer_id):
    return fetch_one("SELECT * FROM consumers WHERE consumer_id = %s", (consumer_id,))


def get_localities():
    rows = fetch_all("SELECT DISTINCT locality FROM consumers ORDER BY locality")
    return [row["locality"] for row in rows]


def get_consumer_details(consumer_id):
    """Everything about one consumer: profile, meter, bills and complaints."""
    consumer = get_consumer(consumer_id)
    if consumer is None:
        return None
    consumer["connections"] = fetch_all(
        "SELECT * FROM water_connections WHERE consumer_id = %s", (consumer_id,))
    consumer["bills"] = fetch_all(
        "SELECT * FROM bills WHERE consumer_id = %s ORDER BY billing_month DESC", (consumer_id,))
    consumer["complaints"] = fetch_all(
        "SELECT * FROM complaints WHERE consumer_id = %s ORDER BY complaint_date DESC", (consumer_id,))
    return consumer


def add_consumer(d):
    """Insert the consumer and its water connection (meter) together."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO consumers (full_name, address, locality, contact_number, email, "
            "connection_type, connection_date, connection_status) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (d["full_name"], d["address"], d["locality"], d["contact_number"],
             d["email"] or None, d["connection_type"], d["connection_date"], d["connection_status"]))
        new_id = cursor.lastrowid
        cursor.execute(
            "INSERT INTO water_connections (consumer_id, meter_number, meter_type, "
            "installation_date, connection_status) VALUES (%s, %s, %s, %s, %s)",
            (new_id, d["meter_number"], d["meter_type"], d["connection_date"], d["connection_status"]))
        conn.commit()          # both inserts succeed together...
        return new_id
    except Exception:
        conn.rollback()        # ...or neither is saved
        raise
    finally:
        cursor.close()
        conn.close()


def update_consumer(consumer_id, d):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE consumers SET full_name = %s, address = %s, locality = %s, "
            "contact_number = %s, email = %s, connection_type = %s, connection_date = %s, "
            "connection_status = %s WHERE consumer_id = %s",
            (d["full_name"], d["address"], d["locality"], d["contact_number"],
             d["email"] or None, d["connection_type"], d["connection_date"],
             d["connection_status"], consumer_id))
        # keep the meter connection status in step with the consumer status
        cursor.execute("UPDATE water_connections SET connection_status = %s WHERE consumer_id = %s",
                       (d["connection_status"], consumer_id))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def delete_consumer(consumer_id):
    # Foreign keys use ON DELETE CASCADE, so connections, bills, payments
    # and complaints of this consumer are removed automatically.
    execute("DELETE FROM consumers WHERE consumer_id = %s", (consumer_id,))


# ===============================================================
# Bills
# ===============================================================

BILL_SELECT = ("SELECT b.*, c.full_name, c.locality, w.meter_number "
               "FROM bills b "
               "JOIN consumers c ON b.consumer_id = c.consumer_id "
               "JOIN water_connections w ON b.connection_id = w.connection_id ")


def get_bills(search="", status="", month=""):
    mark_overdue_bills()
    query = BILL_SELECT + "WHERE 1 = 1"
    params = []
    if search:
        query += " AND (b.bill_id = %s OR b.consumer_id = %s OR c.full_name LIKE %s)"
        params += [to_id(search), to_id(search), "%" + search + "%"]
    if status:
        query += " AND b.payment_status = %s"
        params.append(status)
    if month:
        query += " AND b.billing_month = %s"
        params.append(month)
    query += " ORDER BY b.billing_month DESC, b.bill_id DESC"
    return fetch_all(query, params)


def get_bill(bill_id):
    mark_overdue_bills()
    return fetch_one(BILL_SELECT + "WHERE b.bill_id = %s", (bill_id,))


def get_billing_info(consumer_id):
    """Details needed to generate a new bill: the meter and the last reading."""
    consumer = get_consumer(consumer_id)
    if consumer is None:
        raise ValueError("Consumer ID %s does not exist." % consumer_id)
    connection = fetch_one("SELECT * FROM water_connections WHERE consumer_id = %s "
                           "AND connection_status = 'Active'", (consumer_id,))
    if connection is None:
        raise ValueError("This consumer has no active water connection.")
    last_bill = fetch_one("SELECT current_reading, billing_month FROM bills WHERE connection_id = %s "
                          "ORDER BY billing_month DESC LIMIT 1", (connection["connection_id"],))
    return {
        "consumer_id": consumer_id,
        "full_name": consumer["full_name"],
        "connection_type": consumer["connection_type"],
        "connection_id": connection["connection_id"],
        "meter_number": connection["meter_number"],
        "rate_per_kl": RATE_PER_KL[consumer["connection_type"]],
        "fixed_charge": FIXED_CHARGE,
        "previous_reading": last_bill["current_reading"] if last_bill else 0,
        "has_previous_bill": last_bill is not None,
        "last_billing_month": last_bill["billing_month"] if last_bill else None,
    }


def add_bill(consumer_id, billing_month, previous_reading, current_reading):
    info = get_billing_info(consumer_id)
    if info["has_previous_bill"]:
        previous_reading = info["previous_reading"]      # always trust the database
        if billing_month <= info["last_billing_month"]:
            raise ValueError("A bill up to %s already exists. Choose a later month."
                             % info["last_billing_month"])
    if current_reading < previous_reading:
        raise ValueError("Current reading cannot be less than the previous reading (%d)."
                         % previous_reading)

    consumption = current_reading - previous_reading
    amount = FIXED_CHARGE + RATE_PER_KL[info["connection_type"]] * consumption

    # due date = 20th of the month after the billing month
    year, month = int(billing_month[:4]), int(billing_month[5:])
    if month == 12:
        year, month = year + 1, 1
    else:
        month += 1
    due_date = datetime.date(year, month, 20)

    return execute(
        "INSERT INTO bills (consumer_id, connection_id, billing_month, previous_reading, "
        "current_reading, water_consumption, amount_due, due_date, payment_status) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'Pending')",
        (consumer_id, info["connection_id"], billing_month, previous_reading,
         current_reading, consumption, amount, due_date))


def delete_bill(bill_id):
    execute("DELETE FROM bills WHERE bill_id = %s", (bill_id,))


# ===============================================================
# Payments
# ===============================================================

def get_payments(search="", mode=""):
    query = ("SELECT p.*, b.consumer_id, b.billing_month, c.full_name "
             "FROM payments p "
             "JOIN bills b ON p.bill_id = b.bill_id "
             "JOIN consumers c ON b.consumer_id = c.consumer_id WHERE 1 = 1")
    params = []
    if search:
        query += (" AND (p.payment_id = %s OR p.bill_id = %s OR b.consumer_id = %s "
                  "OR p.transaction_reference LIKE %s OR c.full_name LIKE %s)")
        params += [to_id(search), to_id(search), to_id(search),
                   "%" + search + "%", "%" + search + "%"]
    if mode:
        query += " AND p.payment_mode = %s"
        params.append(mode)
    query += " ORDER BY p.payment_date DESC, p.payment_id DESC"
    return fetch_all(query, params)


def add_payment(bill_id, amount_paid, payment_mode, reference):
    """Record a payment and mark the bill as Paid (both in one transaction)."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM bills WHERE bill_id = %s FOR UPDATE", (bill_id,))
        bill = cursor.fetchone()
        if bill is None:
            raise ValueError("Bill ID %s does not exist." % bill_id)
        if bill["payment_status"] == "Paid":
            raise ValueError("Bill %s has already been paid." % bill_id)
        if float(amount_paid) != float(bill["amount_due"]):
            raise ValueError("Amount paid must be equal to the amount due (Rs %.2f)."
                             % float(bill["amount_due"]))

        if not reference:
            stamp = datetime.datetime.now().strftime("%y%m%d%H%M%S")
            reference = "CASH-" + stamp + "-" + str(bill_id) if payment_mode == "Cash" \
                else "TXN" + stamp + str(bill_id)

        cursor.execute(
            "INSERT INTO payments (bill_id, payment_date, amount_paid, payment_mode, "
            "transaction_reference) VALUES (%s, CURDATE(), %s, %s, %s)",
            (bill_id, amount_paid, payment_mode, reference))
        new_id = cursor.lastrowid
        cursor.execute("UPDATE bills SET payment_status = 'Paid' WHERE bill_id = %s", (bill_id,))
        conn.commit()
        return new_id
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


# ===============================================================
# Complaints
# ===============================================================

def get_complaints(search="", status="", category=""):
    query = ("SELECT m.*, c.full_name, c.locality FROM complaints m "
             "JOIN consumers c ON m.consumer_id = c.consumer_id WHERE 1 = 1")
    params = []
    if search:
        query += (" AND (m.complaint_id = %s OR m.consumer_id = %s OR c.full_name LIKE %s "
                  "OR m.complaint_description LIKE %s)")
        params += [to_id(search), to_id(search), "%" + search + "%", "%" + search + "%"]
    if status:
        query += " AND m.complaint_status = %s"
        params.append(status)
    if category:
        query += " AND m.complaint_category = %s"
        params.append(category)
    query += " ORDER BY m.complaint_date DESC, m.complaint_id DESC"
    return fetch_all(query, params)


def add_complaint(consumer_id, category, description):
    return execute(
        "INSERT INTO complaints (consumer_id, complaint_category, complaint_description, "
        "complaint_date, complaint_status) VALUES (%s, %s, %s, CURDATE(), 'Open')",
        (consumer_id, category, description))


def update_complaint(complaint_id, status, resolution_details):
    if status == "Resolved":
        execute("UPDATE complaints SET complaint_status = %s, resolution_details = %s, "
                "resolution_date = CURDATE() WHERE complaint_id = %s",
                (status, resolution_details, complaint_id))
    else:
        # a complaint that is not resolved has no resolution date
        execute("UPDATE complaints SET complaint_status = %s, resolution_details = NULL, "
                "resolution_date = NULL WHERE complaint_id = %s", (status, complaint_id))


def delete_complaint(complaint_id):
    execute("DELETE FROM complaints WHERE complaint_id = %s", (complaint_id,))


# ===============================================================
# Dashboard
# ===============================================================

def get_dashboard():
    mark_overdue_bills()
    stats = {
        "total_consumers": fetch_one("SELECT COUNT(*) AS n FROM consumers")["n"],
        "active_connections": fetch_one(
            "SELECT COUNT(*) AS n FROM water_connections WHERE connection_status = 'Active'")["n"],
        "pending_bills": fetch_one(
            "SELECT COUNT(*) AS n FROM bills WHERE payment_status <> 'Paid'")["n"],
        "outstanding_amount": fetch_one(
            "SELECT COALESCE(SUM(amount_due), 0) AS n FROM bills "
            "WHERE payment_status <> 'Paid'")["n"],
        "open_complaints": fetch_one(
            "SELECT COUNT(*) AS n FROM complaints WHERE complaint_status <> 'Resolved'")["n"],
    }
    stats["by_locality"] = fetch_all(
        "SELECT locality, COUNT(*) AS total FROM consumers "
        "GROUP BY locality ORDER BY total DESC, locality LIMIT 8")
    months = fetch_all(
        "SELECT billing_month, SUM(amount_due) AS billed, "
        "SUM(CASE WHEN payment_status = 'Paid' THEN amount_due ELSE 0 END) AS collected "
        "FROM bills GROUP BY billing_month ORDER BY billing_month DESC LIMIT 6")
    stats["by_month"] = list(reversed(months))
    stats["recent_complaints"] = fetch_all(
        "SELECT m.complaint_id, m.complaint_category, m.complaint_status, m.complaint_date, "
        "c.full_name, c.locality FROM complaints m "
        "JOIN consumers c ON m.consumer_id = c.consumer_id "
        "WHERE m.complaint_status <> 'Resolved' "
        "ORDER BY m.complaint_date DESC, m.complaint_id DESC LIMIT 5")
    return stats
