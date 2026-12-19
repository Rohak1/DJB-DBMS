from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from datetime import date

app = Flask(__name__)
app.secret_key = "djb-school-project"

# Change this password to your MySQL password.
DB_CONFIG = {"host": "localhost", "user": "root", "password": "password", "database": "delhi_jal_board"}


# Open a fresh MySQL connection for each database operation.
def connect_db():
    return mysql.connector.connect(**DB_CONFIG)


# Run a SELECT query and return rows as dictionaries for easy template access.
def get_rows(sql, values=()):
    con = connect_db()
    cur = con.cursor(dictionary=True)
    cur.execute(sql, values)
    rows = cur.fetchall()
    cur.close()
    con.close()
    return rows


# Run an INSERT, UPDATE, or DELETE statement and commit the transaction.
def run_sql(sql, values=()):
    con = connect_db()
    cur = con.cursor()
    cur.execute(sql, values)
    con.commit()
    new_id = cur.lastrowid
    cur.close()
    con.close()
    return new_id


@app.route('/')
def index():
    """Build the dashboard summary and chart datasets from live database records."""
    stats = {
        "consumers": get_rows("SELECT COUNT(*) AS n FROM consumers")[0]["n"],
        "bills": get_rows("SELECT COUNT(*) AS n FROM bills")[0]["n"],
        "pending": get_rows("SELECT COUNT(*) AS n FROM bills WHERE payment_status != 'Paid'")[0]["n"],
        "complaints": get_rows("SELECT COUNT(*) AS n FROM complaints WHERE complaint_status != 'Resolved'")[0]["n"]
    }

    # Keep every known bill status in the chart, including statuses with zero records.
    bill_status_rows = get_rows(
        "SELECT payment_status, COUNT(*) AS total FROM bills GROUP BY payment_status"
    )
    bill_status_lookup = {row["payment_status"]: row["total"] for row in bill_status_rows}
    bill_status = [
        {"label": label, "total": bill_status_lookup.get(label, 0)}
        for label in ("Paid", "Pending", "Overdue")
    ]

    # Group the most recent six calendar months; missing months display as zero.
    monthly_rows = get_rows("""
        SELECT billing_month, SUM(amount_due) AS billed,
               SUM(CASE WHEN payment_status = 'Paid' THEN amount_due ELSE 0 END) AS collected
        FROM bills
        WHERE billing_month >= DATE_FORMAT(DATE_SUB(CURDATE(), INTERVAL 5 MONTH), '%Y-%m')
        GROUP BY billing_month
        ORDER BY billing_month
    """)
    monthly_lookup = {row["billing_month"]: row for row in monthly_rows}
    month_labels = []
    monthly_billed = []
    monthly_collected = []
    current_month = date.today().replace(day=1)
    for offset in range(5, -1, -1):
        # Convert year/month to a linear month index for exact calendar arithmetic.
        month_index = current_month.year * 12 + current_month.month - 1 - offset
        year, zero_based_month = divmod(month_index, 12)
        month_date = date(year, zero_based_month + 1, 1)
        month_key = month_date.strftime("%Y-%m")
        row = monthly_lookup.get(month_key, {})
        month_labels.append(month_date.strftime("%b %Y"))
        monthly_billed.append(float(row.get("billed") or 0))
        monthly_collected.append(float(row.get("collected") or 0))

    # Complaint status distribution provides a quick view of unresolved workload.
    complaint_rows = get_rows(
        "SELECT complaint_status, COUNT(*) AS total FROM complaints GROUP BY complaint_status"
    )
    complaint_lookup = {row["complaint_status"]: row["total"] for row in complaint_rows}
    complaint_status = [
        {"label": label, "total": complaint_lookup.get(label, 0)}
        for label in ("Open", "In Progress", "Resolved")
    ]

    recent = get_rows("SELECT b.bill_id, c.full_name, b.amount_due, b.payment_status FROM bills b JOIN consumers c ON b.consumer_id=c.consumer_id ORDER BY b.bill_id DESC LIMIT 6")
    return render_template(
        'index.html', stats=stats, recent=recent,
        bill_status=bill_status, complaint_status=complaint_status,
        month_labels=month_labels, monthly_billed=monthly_billed,
        monthly_collected=monthly_collected
    )


# Consumer records: create a consumer with its meter, then support search/list views.
@app.route('/consumers', methods=['GET', 'POST'])
def consumers_page():
    if request.method == 'POST':
        f = request.form
        if not f.get('full_name') or not f.get('address') or not f.get('locality') or len(f.get('contact_number','')) != 10:
            flash('Enter the name, address, locality and a 10-digit contact number.', 'error')
        else:
            con = connect_db(); cur = con.cursor()
            cur.execute("INSERT INTO consumers (full_name,address,locality,contact_number,email,connection_type,connection_date,connection_status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", (f['full_name'],f['address'],f['locality'],f['contact_number'],f.get('email') or None,f['connection_type'],f['connection_date'],f['connection_status']))
            cid = cur.lastrowid
            cur.execute("INSERT INTO water_connections (consumer_id,meter_number,meter_type,installation_date,connection_status) VALUES (%s,%s,%s,%s,%s)", (cid,f['meter_number'],f['meter_type'],f['connection_date'],f['connection_status']))
            con.commit(); cur.close(); con.close()
            flash('Consumer added successfully.')
        return redirect(url_for('consumers_page'))
    search = request.args.get('search','').strip()
    sql = "SELECT c.*, w.meter_number FROM consumers c LEFT JOIN water_connections w ON c.consumer_id=w.consumer_id WHERE c.full_name LIKE %s OR c.locality LIKE %s OR c.contact_number LIKE %s OR CAST(c.consumer_id AS CHAR) LIKE %s ORDER BY c.consumer_id"
    like = '%' + search + '%'
    consumers = get_rows(sql, (like,like,like,like))
    return render_template('consumers.html', consumers=consumers, search=search)


# Edit an existing consumer and synchronize the linked connection status.
@app.route('/consumer/<int:consumer_id>', methods=['GET','POST'])
def consumer_edit(consumer_id):
    if request.method == 'POST':
        f=request.form
        run_sql("UPDATE consumers SET full_name=%s,address=%s,locality=%s,contact_number=%s,email=%s,connection_type=%s,connection_date=%s,connection_status=%s WHERE consumer_id=%s", (f['full_name'],f['address'],f['locality'],f['contact_number'],f.get('email') or None,f['connection_type'],f['connection_date'],f['connection_status'],consumer_id))
        run_sql("UPDATE water_connections SET connection_status=%s WHERE consumer_id=%s", (f['connection_status'], consumer_id))
        flash('Consumer details updated.')
        return redirect(url_for('consumers_page'))
    consumer=get_rows("SELECT c.*,w.meter_number,w.meter_type FROM consumers c LEFT JOIN water_connections w ON c.consumer_id=w.consumer_id WHERE c.consumer_id=%s",(consumer_id,))
    if not consumer: flash('Consumer not found.','error'); return redirect(url_for('consumers_page'))
    return render_template('consumer_edit.html', c=consumer[0])


# Deleting a consumer also removes dependent rows through database cascades.
@app.route('/consumer/<int:consumer_id>/delete', methods=['POST'])
def consumer_delete(consumer_id):
    run_sql("DELETE FROM consumers WHERE consumer_id=%s",(consumer_id,))
    flash('Consumer and linked records deleted.')
    return redirect(url_for('consumers_page'))


# Bill generation applies the project's illustrative tariff to meter consumption.
@app.route('/bills', methods=['GET','POST'])
def bills_page():
    if request.method == 'POST':
        f=request.form
        previous=int(f.get('previous_reading') or 0); current=int(f.get('current_reading') or 0)
        if current < previous:
            flash('Current reading cannot be less than previous reading.','error')
        else:
            person=get_rows("SELECT c.consumer_id,c.connection_type,w.connection_id FROM consumers c JOIN water_connections w ON c.consumer_id=w.consumer_id WHERE c.consumer_id=%s",(f['consumer_id'],))
            if person:
                rate={'Domestic':12,'Commercial':35,'Industrial':50}[person[0]['connection_type']]
                amount=100+(current-previous)*rate
                run_sql("INSERT INTO bills (consumer_id,connection_id,billing_month,previous_reading,current_reading,water_consumption,amount_due,due_date,payment_status) VALUES (%s,%s,%s,%s,%s,%s,%s,DATE_ADD(STR_TO_DATE(CONCAT(%s,'-01'),'%Y-%m-%d'), INTERVAL 19 DAY),'Pending')",(f['consumer_id'],person[0]['connection_id'],f['billing_month'],previous,current,current-previous,amount,f['billing_month']))
                flash('Bill generated successfully.')
            else: flash('Consumer ID not found.','error')
        return redirect(url_for('bills_page'))
    search=request.args.get('search','').strip(); status=request.args.get('status','')
    bills=get_rows("SELECT b.*,c.full_name FROM bills b JOIN consumers c ON b.consumer_id=c.consumer_id WHERE (c.full_name LIKE %s OR CAST(b.bill_id AS CHAR) LIKE %s) AND (%s='' OR b.payment_status=%s) ORDER BY b.bill_id DESC",('%'+search+'%','%'+search+'%',status,status))
    consumers=get_rows("SELECT consumer_id,full_name FROM consumers ORDER BY full_name")
    return render_template('bills.html',bills=bills,consumers=consumers,search=search,status=status)


# Remove a bill; related payment rows follow the SQL cascade rule.
@app.route('/bill/<int:bill_id>/delete',methods=['POST'])
def bill_delete(bill_id):
    run_sql("DELETE FROM bills WHERE bill_id=%s",(bill_id,)); flash('Bill deleted.'); return redirect(url_for('bills_page'))


# Payment entry records the transaction and marks its bill as paid.
@app.route('/payments',methods=['GET','POST'])
def payments_page():
    if request.method=='POST':
        f=request.form
        bill=get_rows("SELECT amount_due FROM bills WHERE bill_id=%s AND payment_status!='Paid'",(f['bill_id'],))
        if bill:
            run_sql("INSERT INTO payments (bill_id,payment_date,amount_paid,payment_mode,transaction_reference) VALUES (%s,%s,%s,%s,%s)",(f['bill_id'],date.today(),bill[0]['amount_due'],f['payment_mode'],f['transaction_reference']))
            run_sql("UPDATE bills SET payment_status='Paid' WHERE bill_id=%s",(f['bill_id'],))
            flash('Payment recorded and bill marked Paid.')
        else: flash('Bill not found or already paid.','error')
        return redirect(url_for('payments_page'))
    payments=get_rows("SELECT p.*,b.consumer_id,c.full_name FROM payments p JOIN bills b ON p.bill_id=b.bill_id JOIN consumers c ON b.consumer_id=c.consumer_id ORDER BY p.payment_id DESC")
    unpaid=get_rows("SELECT b.bill_id,b.consumer_id,c.full_name,b.amount_due FROM bills b JOIN consumers c ON b.consumer_id=c.consumer_id WHERE b.payment_status!='Paid' ORDER BY b.bill_id")
    return render_template('payments.html',payments=payments,unpaid=unpaid)


# Complaint routes register new issues and update their resolution progress.
@app.route('/complaints',methods=['GET','POST'])
def complaints_page():
    if request.method=='POST':
        f=request.form
        if f.get('action')=='update':
            run_sql("UPDATE complaints SET complaint_status=%s,resolution_details=%s,resolution_date=IF(%s='Resolved',CURDATE(),NULL) WHERE complaint_id=%s",(f['complaint_status'],f.get('resolution_details',''),f['complaint_status'],f['complaint_id']))
            flash('Complaint updated.')
        else:
            run_sql("INSERT INTO complaints (consumer_id,complaint_category,complaint_description,complaint_date) VALUES (%s,%s,%s,CURDATE())",(f['consumer_id'],f['complaint_category'],f['complaint_description']))
            flash('Complaint registered.')
        return redirect(url_for('complaints_page'))
    complaints=get_rows("SELECT x.*,c.full_name FROM complaints x JOIN consumers c ON x.consumer_id=c.consumer_id ORDER BY x.complaint_id DESC")
    consumers=get_rows("SELECT consumer_id,full_name FROM consumers ORDER BY full_name")
    return render_template('complaints.html',complaints=complaints,consumers=consumers)


# Remove a complaint from the register.
@app.route('/complaint/<int:complaint_id>/delete',methods=['POST'])
def complaint_delete(complaint_id):
    run_sql("DELETE FROM complaints WHERE complaint_id=%s",(complaint_id,)); flash('Complaint deleted.'); return redirect(url_for('complaints_page'))


if __name__ == '__main__':
    app.run(debug=True)
