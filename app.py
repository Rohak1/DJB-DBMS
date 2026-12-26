from flask import Flask, render_template, request, redirect, url_for, flash, session
import os
import mysql.connector
from datetime import date, datetime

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


# ============================================================
# LOGIN SYSTEM: login, signup, logout and page protection
# ============================================================

# Pages that anyone can open without logging in.
PUBLIC_PAGES = ('login', 'signup', 'static')

# Pages a logged-in consumer is allowed to open. Everything else is admin only.
CONSUMER_PAGES = ('portal_home', 'portal_bills', 'portal_pay', 'portal_complaints', 'logout')

# Fixed choices used by the signup and complaint forms.
CONNECTION_TYPES = ['Domestic', 'Commercial', 'Industrial']
METER_TYPES = ['Mechanical', 'Digital', 'Smart']
ONLINE_MODES = ['UPI', 'Net Banking', 'Card']

# Password given to consumers who are added by the admin.
DEFAULT_PASSWORD = 'consumer123'
COMPLAINT_CATEGORIES = ['Water Leakage', 'Low Pressure', 'Contaminated Water', 'No Water Supply', 'Billing Issue', 'Meter Problem', 'Other']


# Each type of user starts on a different page after logging in.
def home_for(role):
    if role == 'admin':
        return url_for('index')
    return url_for('portal_home')


# Flask runs this before every request. It sends visitors who are not logged in
# to the login page and keeps consumers out of the admin pages.
@app.before_request
def check_login():
    page = request.endpoint
    if page is None or page in PUBLIC_PAGES:
        return None
    if 'user_id' not in session:
        if page != 'index':   # no warning when someone simply opens the site
            flash('Please log in first.', 'error')
        return redirect(url_for('login'))
    if session['role'] != 'admin' and page not in CONSUMER_PAGES:
        return redirect(url_for('portal_home'))
    # The consumer pages need a consumer record, which the admin does not have.
    if session['role'] == 'admin' and page.startswith('portal_'):
        return redirect(url_for('index'))
    # If the admin deletes a consumer who is logged in, log that consumer out.
    if session['role'] == 'consumer' and page != 'logout':
        found = get_rows("SELECT consumer_id FROM consumers WHERE consumer_id=%s", (session['consumer_id'],))
        if not found:
            session.clear()
            flash('Your consumer record no longer exists.', 'error')
            return redirect(url_for('login'))
    return None


# The first page of the website: login form (with a link to the signup form).
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(home_for(session['role']))
    role = request.form.get('role', 'consumer')
    if request.method == 'POST':
        name = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = get_rows("SELECT * FROM users WHERE username=%s AND role=%s", (name, role))
        # Log in only if a user with this name exists and the typed password matches.
        if user and user[0]['password'] == password:
            session.clear()
            session['user_id'] = user[0]['user_id']
            session['role'] = user[0]['role']
            session['name'] = user[0]['username']
            session['consumer_id'] = user[0]['consumer_id']
            return redirect(home_for(role))
        flash('Wrong name or password for this type of account.', 'error')
    return render_template('login.html', tab=request.args.get('tab', 'login'), form={}, role=role)


# New consumers register here. Three rows are saved together:
# the consumer, the water connection (meter) and the login account.
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'GET':
        return redirect(url_for('login', tab='signup'))
    f = request.form
    name = f.get('full_name', '').strip()
    contact = f.get('contact_number', '').strip()
    email = f.get('email', '').strip()
    meter_no = f.get('meter_number', '').strip()
    password = f.get('password', '')

    # Check the details one by one and stop at the first problem.
    problem = None
    if len(name) < 3:
        problem = 'Enter your full name (at least 3 letters).'
    elif not f.get('address', '').strip() or not f.get('locality', '').strip():
        problem = 'Address and locality are required.'
    elif not (contact.isdigit() and len(contact) == 10):
        problem = 'Contact number must be exactly 10 digits.'
    elif email and '@' not in email:
        problem = 'Enter a valid email address or leave it empty.'
    elif f.get('connection_type') not in CONNECTION_TYPES:
        problem = 'Choose a connection type.'
    elif f.get('meter_type') not in METER_TYPES:
        problem = 'Choose a meter type.'
    elif not meter_no:
        problem = 'Enter the meter number printed on your water meter.'
    elif len(password) < 6 or len(password) > 50:
        problem = 'Password must have 6 to 50 characters.'
    elif password != f.get('confirm_password', ''):
        problem = 'The two passwords do not match.'
    elif get_rows("SELECT user_id FROM users WHERE username=%s", (name,)):
        problem = 'An account with this name already exists. Log in instead, or add a middle name or initial.'
    elif get_rows("SELECT connection_id FROM water_connections WHERE meter_number=%s", (meter_no,)):
        problem = 'This meter number is already registered.'
    if problem:
        flash(problem, 'error')
        return render_template('login.html', tab='signup', form=f, role='consumer')

    con = connect_db()
    cur = con.cursor()
    try:
        cur.execute("INSERT INTO consumers (full_name,address,locality,contact_number,email,connection_type,connection_date,connection_status) VALUES (%s,%s,%s,%s,%s,%s,%s,'Active')",
                    (name, f['address'].strip(), f['locality'].strip(), contact, email or None, f['connection_type'], date.today()))
        cid = cur.lastrowid
        cur.execute("INSERT INTO water_connections (consumer_id,meter_number,meter_type,installation_date,connection_status) VALUES (%s,%s,%s,%s,'Active')",
                    (cid, meter_no, f['meter_type'], date.today()))
        cur.execute("INSERT INTO users (username,password,role,consumer_id) VALUES (%s,%s,'consumer',%s)",
                    (name, password, cid))
        con.commit()
    except mysql.connector.Error:
        con.rollback()   # undo everything if any one of the three inserts failed
        flash('Could not create the account. Please check the details and try again.', 'error')
        return render_template('login.html', tab='signup', form=f, role='consumer')
    finally:
        cur.close()
        con.close()
    flash('Account created! Your consumer ID is ' + str(cid) + '. You can log in now.')
    return redirect(url_for('login'))


# Forget the logged-in user and go back to the login page.
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.')
    return redirect(url_for('login'))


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
        elif get_rows("SELECT user_id FROM users WHERE username=%s", (f['full_name'].strip(),)):
            flash('A login with this name already exists. Add a middle name or initial to make it different.', 'error')
        else:
            con = connect_db(); cur = con.cursor()
            cur.execute("INSERT INTO consumers (full_name,address,locality,contact_number,email,connection_type,connection_date,connection_status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", (f['full_name'],f['address'],f['locality'],f['contact_number'],f.get('email') or None,f['connection_type'],f['connection_date'],f['connection_status']))
            cid = cur.lastrowid
            cur.execute("INSERT INTO water_connections (consumer_id,meter_number,meter_type,installation_date,connection_status) VALUES (%s,%s,%s,%s,%s)", (cid,f['meter_number'],f['meter_type'],f['connection_date'],f['connection_status']))
            # Give the new consumer a login too: their name + the default password.
            cur.execute("INSERT INTO users (username,password,role,consumer_id) VALUES (%s,%s,'consumer',%s)", (f['full_name'].strip(), DEFAULT_PASSWORD, cid))
            con.commit(); cur.close(); con.close()
            flash('Consumer added. They can log in with their name and the password ' + DEFAULT_PASSWORD + '.')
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
        # The login name must stay unique, so check it before saving anything.
        clash = get_rows("SELECT user_id FROM users WHERE username=%s AND (consumer_id IS NULL OR consumer_id!=%s)", (f['full_name'].strip(), consumer_id))
        if clash:
            flash('Another login already uses this name. Add a middle name or initial.', 'error')
            return redirect(url_for('consumer_edit', consumer_id=consumer_id))
        run_sql("UPDATE consumers SET full_name=%s,address=%s,locality=%s,contact_number=%s,email=%s,connection_type=%s,connection_date=%s,connection_status=%s WHERE consumer_id=%s", (f['full_name'],f['address'],f['locality'],f['contact_number'],f.get('email') or None,f['connection_type'],f['connection_date'],f['connection_status'],consumer_id))
        run_sql("UPDATE water_connections SET connection_status=%s WHERE consumer_id=%s", (f['connection_status'], consumer_id))
        # The login name follows the consumer's name.
        run_sql("UPDATE users SET username=%s WHERE consumer_id=%s", (f['full_name'].strip(), consumer_id))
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


# ============================================================
# CONSUMER PORTAL: the pages a logged-in consumer can use.
# Every query below uses session['consumer_id'], so a consumer
# can only ever see or pay their own records.
# ============================================================

# Home page: account details, a short billing summary and unpaid bills.
@app.route('/my')
def portal_home():
    cid = session['consumer_id']
    consumer = get_rows("SELECT c.*,w.meter_number,w.meter_type FROM consumers c LEFT JOIN water_connections w ON c.consumer_id=w.consumer_id WHERE c.consumer_id=%s", (cid,))[0]
    summary = {
        "bills": get_rows("SELECT COUNT(*) AS n FROM bills WHERE consumer_id=%s", (cid,))[0]["n"],
        "unpaid": get_rows("SELECT COUNT(*) AS n FROM bills WHERE consumer_id=%s AND payment_status!='Paid'", (cid,))[0]["n"],
        "due": get_rows("SELECT COALESCE(SUM(amount_due),0) AS n FROM bills WHERE consumer_id=%s AND payment_status!='Paid'", (cid,))[0]["n"],
        "complaints": get_rows("SELECT COUNT(*) AS n FROM complaints WHERE consumer_id=%s AND complaint_status!='Resolved'", (cid,))[0]["n"]
    }
    unpaid = get_rows("SELECT * FROM bills WHERE consumer_id=%s AND payment_status!='Paid' ORDER BY due_date", (cid,))
    return render_template('user_home.html', consumer=consumer, summary=summary, unpaid=unpaid)


# All bills of this consumer (with a status filter) and their payment history.
@app.route('/my/bills')
def portal_bills():
    cid = session['consumer_id']
    status = request.args.get('status', '')
    bills = get_rows("SELECT * FROM bills WHERE consumer_id=%s AND (%s='' OR payment_status=%s) ORDER BY billing_month DESC, bill_id DESC", (cid, status, status))
    payments = get_rows("SELECT p.*,b.billing_month FROM payments p JOIN bills b ON p.bill_id=b.bill_id WHERE b.consumer_id=%s ORDER BY p.payment_id DESC", (cid,))
    return render_template('user_bills.html', bills=bills, payments=payments, status=status, modes=ONLINE_MODES)


# Pay one bill online. This is a demo: no real money is moved.
@app.route('/my/pay/<int:bill_id>', methods=['POST'])
def portal_pay(bill_id):
    cid = session['consumer_id']
    mode = request.form.get('payment_mode', '')
    # The bill must belong to the logged-in consumer and must not be paid already.
    bill = get_rows("SELECT amount_due FROM bills WHERE bill_id=%s AND consumer_id=%s AND payment_status!='Paid'", (bill_id, cid))
    if not bill:
        flash('That bill was not found or is already paid.', 'error')
    elif mode not in ONLINE_MODES:
        flash('Choose a payment mode.', 'error')
    else:
        # Reference = WEB + date/time + bill id, which is always unique.
        ref = 'WEB' + datetime.now().strftime('%y%m%d%H%M%S') + str(bill_id)
        con = connect_db()
        cur = con.cursor()
        cur.execute("INSERT INTO payments (bill_id,payment_date,amount_paid,payment_mode,transaction_reference) VALUES (%s,%s,%s,%s,%s)", (bill_id, date.today(), bill[0]['amount_due'], mode, ref))
        cur.execute("UPDATE bills SET payment_status='Paid' WHERE bill_id=%s", (bill_id,))
        con.commit()   # payment and bill status are saved together
        cur.close()
        con.close()
        flash('Payment successful. Reference: ' + ref)
    return redirect(url_for('portal_bills'))


# Register a new complaint and see the progress of earlier ones.
@app.route('/my/complaints', methods=['GET', 'POST'])
def portal_complaints():
    cid = session['consumer_id']
    if request.method == 'POST':
        category = request.form.get('complaint_category', '')
        description = request.form.get('complaint_description', '').strip()
        if category not in COMPLAINT_CATEGORIES:
            flash('Choose a complaint category.', 'error')
        elif len(description) < 10:
            flash('Please describe the problem in at least 10 characters.', 'error')
        else:
            run_sql("INSERT INTO complaints (consumer_id,complaint_category,complaint_description,complaint_date) VALUES (%s,%s,%s,CURDATE())", (cid, category, description))
            flash('Complaint registered. We will update its status here.')
        return redirect(url_for('portal_complaints'))
    complaints = get_rows("SELECT * FROM complaints WHERE consumer_id=%s ORDER BY complaint_id DESC", (cid,))
    return render_template('user_complaints.html', complaints=complaints, categories=COMPLAINT_CATEGORIES)


# ============================================================
# FIRST-TIME SETUP: create the database and tables if they are missing
# ============================================================

# Run every statement of an .sql file using the cursor we are given.
def run_sql_file(cur, path):
    with open(path, encoding='utf-8') as f:
        lines = f.readlines()
    # remove the -- comments, then split the file into single statements
    script = ''.join(line.split('--')[0] + '\n' for line in lines)
    for statement in script.split(';'):
        if statement.strip():
            cur.execute(statement)


# Create the database, tables and sample data only if they do not exist yet.
# If the tables already exist nothing is changed, so saved data is safe.
def setup_database():
    sql_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database', 'delhi_jal_board.sql')
    config = dict(DB_CONFIG)
    db_name = config.pop('database')       # connect to MySQL without choosing a database
    con = mysql.connector.connect(**config)
    cur = con.cursor()
    cur.execute("CREATE DATABASE IF NOT EXISTS " + db_name)
    cur.execute("USE " + db_name)
    cur.execute("SHOW TABLES LIKE 'consumers'")
    if cur.fetchone() is None:
        print('Creating the tables and sample data...')
        run_sql_file(cur, sql_file)
        con.commit()
    cur.close()
    con.close()


if __name__ == '__main__':
    try:
        setup_database()
    except mysql.connector.Error as error:
        print('Could not set up the database:', error)
        print('Check that MySQL is running and the password in DB_CONFIG is correct.')
        raise SystemExit(1)
    app.run(debug=True)
