"""
app.py
------
Flask application for the Delhi Jal Board DBMS.

Page routes   -> show the HTML pages (templates/)
/api/ routes  -> the JavaScript on each page calls these and gets JSON back.
All database work is done by the functions in database.py.
"""

import datetime
import re

import mysql.connector
from flask import Flask, jsonify, render_template, request

import database as db

app = Flask(__name__)

CONNECTION_TYPES = ["Domestic", "Commercial", "Industrial"]
CONNECTION_STATUSES = ["Active", "Inactive", "Disconnected"]
METER_TYPES = ["Mechanical", "Digital", "Smart"]
PAYMENT_MODES = ["UPI", "Cash", "Net Banking", "Card", "Cheque"]
COMPLAINT_CATEGORIES = ["Water Leakage", "Low Pressure", "Contaminated Water",
                        "No Water Supply", "Billing Issue", "Meter Problem", "Other"]
COMPLAINT_STATUSES = ["Open", "In Progress", "Resolved"]


# ===============================================================
# Pages
# ===============================================================

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/consumers")
def consumers_page():
    return render_template("consumers.html", types=CONNECTION_TYPES,
                           statuses=CONNECTION_STATUSES, meters=METER_TYPES)


@app.route("/bills")
def bills_page():
    return render_template("bills.html")


@app.route("/payments")
def payments_page():
    return render_template("payments.html", modes=PAYMENT_MODES)


@app.route("/complaints")
def complaints_page():
    return render_template("complaints.html", categories=COMPLAINT_CATEGORIES,
                           statuses=COMPLAINT_STATUSES)


# ===============================================================
# Error handling (every error is sent to the browser as JSON)
# ===============================================================

@app.errorhandler(ValueError)
def handle_value_error(error):
    return jsonify({"error": str(error)}), 400


@app.errorhandler(mysql.connector.Error)
def handle_database_error(error):
    code = getattr(error, "errno", None)
    if code == 1062:
        message = "This value already exists (for example a duplicate meter number or reference)."
    elif code == 1452:
        message = "The related record does not exist."
    elif code == 3819:
        message = "The values entered break a database rule. Please check them."
    elif code in (1045, 2003, 1049):
        message = "Cannot connect to MySQL. Check the settings in database.py and make sure the database is created."
    else:
        message = "Database error: " + str(error)
    # 1062, 1452 and 3819 are mistakes in the data entered, the rest are server problems
    status_code = 400 if code in (1062, 1452, 3819) else 500
    return jsonify({"error": message}), status_code


# ===============================================================
# Validation helpers
# ===============================================================

def get_json():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError("Invalid request data.")
    return data


def text(data, key):
    """Read a field from the request as trimmed text."""
    value = data.get(key)
    if value is None:
        return ""
    return str(value).strip()


def whole_number(data, key, label):
    value = text(data, key)
    if not value.isdigit():
        raise ValueError(label + " must be a whole number.")
    return int(value)


def check_date(value, label):
    try:
        datetime.datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        raise ValueError(label + " must be a valid date.")


def read_consumer(data, is_new):
    """Validate the consumer form and return a clean dictionary."""
    consumer = {
        "full_name": text(data, "full_name"),
        "address": text(data, "address"),
        "locality": text(data, "locality"),
        "contact_number": text(data, "contact_number"),
        "email": text(data, "email"),
        "connection_type": text(data, "connection_type"),
        "connection_date": text(data, "connection_date"),
        "connection_status": text(data, "connection_status"),
    }
    if len(consumer["full_name"]) < 3:
        raise ValueError("Full name must have at least 3 characters.")
    if not consumer["address"]:
        raise ValueError("Address is required.")
    if not consumer["locality"]:
        raise ValueError("Locality is required.")
    if not re.fullmatch(r"[0-9]{10}", consumer["contact_number"]):
        raise ValueError("Contact number must be exactly 10 digits.")
    if consumer["email"] and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", consumer["email"]):
        raise ValueError("Email address is not valid.")
    if consumer["connection_type"] not in CONNECTION_TYPES:
        raise ValueError("Select a valid connection type.")
    if consumer["connection_status"] not in CONNECTION_STATUSES:
        raise ValueError("Select a valid connection status.")
    check_date(consumer["connection_date"], "Connection date")
    if consumer["connection_date"] > str(datetime.date.today()):
        raise ValueError("Connection date cannot be in the future.")

    if is_new:
        consumer["meter_number"] = text(data, "meter_number")
        consumer["meter_type"] = text(data, "meter_type")
        if not consumer["meter_number"]:
            raise ValueError("Meter number is required.")
        if consumer["meter_type"] not in METER_TYPES:
            raise ValueError("Select a valid meter type.")
    return consumer


# ===============================================================
# API: dashboard
# ===============================================================

@app.route("/api/dashboard")
def api_dashboard():
    return jsonify(db.get_dashboard())


# ===============================================================
# API: consumers
# ===============================================================

@app.route("/api/consumers", methods=["GET"])
def api_get_consumers():
    rows = db.get_consumers(
        request.args.get("search", "").strip(),
        request.args.get("locality", ""),
        request.args.get("status", ""),
        request.args.get("type", ""))
    return jsonify(rows)


@app.route("/api/localities")
def api_localities():
    return jsonify(db.get_localities())


@app.route("/api/consumers/<int:consumer_id>", methods=["GET"])
def api_get_consumer(consumer_id):
    consumer = db.get_consumer_details(consumer_id)
    if consumer is None:
        return jsonify({"error": "Consumer not found."}), 404
    return jsonify(consumer)


@app.route("/api/consumers", methods=["POST"])
def api_add_consumer():
    consumer = read_consumer(get_json(), is_new=True)
    new_id = db.add_consumer(consumer)
    return jsonify({"message": "Consumer registered with ID %d." % new_id, "id": new_id}), 201


@app.route("/api/consumers/<int:consumer_id>", methods=["PUT"])
def api_update_consumer(consumer_id):
    if db.get_consumer(consumer_id) is None:
        return jsonify({"error": "Consumer not found."}), 404
    consumer = read_consumer(get_json(), is_new=False)
    db.update_consumer(consumer_id, consumer)
    return jsonify({"message": "Consumer %d updated." % consumer_id})


@app.route("/api/consumers/<int:consumer_id>", methods=["DELETE"])
def api_delete_consumer(consumer_id):
    if db.get_consumer(consumer_id) is None:
        return jsonify({"error": "Consumer not found."}), 404
    db.delete_consumer(consumer_id)
    return jsonify({"message": "Consumer %d and all related records deleted." % consumer_id})


@app.route("/api/consumers/<int:consumer_id>/billing-info")
def api_billing_info(consumer_id):
    return jsonify(db.get_billing_info(consumer_id))


# ===============================================================
# API: bills
# ===============================================================

@app.route("/api/bills", methods=["GET"])
def api_get_bills():
    rows = db.get_bills(
        request.args.get("search", "").strip(),
        request.args.get("status", ""),
        request.args.get("month", ""))
    return jsonify(rows)


@app.route("/api/bills/<int:bill_id>", methods=["GET"])
def api_get_bill(bill_id):
    bill = db.get_bill(bill_id)
    if bill is None:
        return jsonify({"error": "Bill ID %d does not exist." % bill_id}), 404
    return jsonify(bill)


@app.route("/api/bills", methods=["POST"])
def api_add_bill():
    data = get_json()
    consumer_id = whole_number(data, "consumer_id", "Consumer ID")
    billing_month = text(data, "billing_month")
    if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", billing_month):
        raise ValueError("Select a valid billing month.")
    previous = text(data, "previous_reading") or "0"
    if not previous.isdigit():
        raise ValueError("Previous reading must be a whole number.")
    current = whole_number(data, "current_reading", "Current reading")
    new_id = db.add_bill(consumer_id, billing_month, int(previous), current)
    return jsonify({"message": "Bill %d generated." % new_id, "id": new_id}), 201


@app.route("/api/bills/<int:bill_id>", methods=["DELETE"])
def api_delete_bill(bill_id):
    if db.get_bill(bill_id) is None:
        return jsonify({"error": "Bill not found."}), 404
    db.delete_bill(bill_id)
    return jsonify({"message": "Bill %d deleted." % bill_id})


# ===============================================================
# API: payments
# ===============================================================

@app.route("/api/payments", methods=["GET"])
def api_get_payments():
    rows = db.get_payments(request.args.get("search", "").strip(),
                           request.args.get("mode", ""))
    return jsonify(rows)


@app.route("/api/payments", methods=["POST"])
def api_add_payment():
    data = get_json()
    bill_id = whole_number(data, "bill_id", "Bill ID")
    mode = text(data, "payment_mode")
    if mode not in PAYMENT_MODES:
        raise ValueError("Select a valid payment mode.")
    try:
        amount = float(text(data, "amount_paid"))
    except ValueError:
        raise ValueError("Amount paid must be a number.")
    new_id = db.add_payment(bill_id, amount, mode, text(data, "transaction_reference"))
    return jsonify({"message": "Payment %d recorded. Bill %d is now Paid." % (new_id, bill_id),
                    "id": new_id}), 201


# ===============================================================
# API: complaints
# ===============================================================

@app.route("/api/complaints", methods=["GET"])
def api_get_complaints():
    rows = db.get_complaints(request.args.get("search", "").strip(),
                             request.args.get("status", ""),
                             request.args.get("category", ""))
    return jsonify(rows)


@app.route("/api/complaints", methods=["POST"])
def api_add_complaint():
    data = get_json()
    consumer_id = whole_number(data, "consumer_id", "Consumer ID")
    category = text(data, "complaint_category")
    description = text(data, "complaint_description")
    if category not in COMPLAINT_CATEGORIES:
        raise ValueError("Select a valid complaint category.")
    if len(description) < 10:
        raise ValueError("Please describe the complaint in at least 10 characters.")
    if db.get_consumer(consumer_id) is None:
        raise ValueError("Consumer ID %d does not exist." % consumer_id)
    new_id = db.add_complaint(consumer_id, category, description)
    return jsonify({"message": "Complaint %d registered." % new_id, "id": new_id}), 201


@app.route("/api/complaints/<int:complaint_id>", methods=["PUT"])
def api_update_complaint(complaint_id):
    data = get_json()
    status = text(data, "complaint_status")
    details = text(data, "resolution_details")
    if status not in COMPLAINT_STATUSES:
        raise ValueError("Select a valid complaint status.")
    if status == "Resolved" and len(details) < 5:
        raise ValueError("Enter the resolution details before marking a complaint as Resolved.")
    db.update_complaint(complaint_id, status, details)
    return jsonify({"message": "Complaint %d updated." % complaint_id})


@app.route("/api/complaints/<int:complaint_id>", methods=["DELETE"])
def api_delete_complaint(complaint_id):
    db.delete_complaint(complaint_id)
    return jsonify({"message": "Complaint %d deleted." % complaint_id})


# ===============================================================
# Run the app
# ===============================================================

if __name__ == "__main__":
    try:
        db.setup_database()      # creates the database the first time
    except Exception as error:
        print("\nCould not set up the database:", error)
        print("Check that MySQL is running and the password in database.py is correct.")
        raise SystemExit(1)
    app.run(debug=True)
