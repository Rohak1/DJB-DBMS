# Delhi Jal Board Management System

A Class 12 CBSE Computer Science project built with **Python, Flask, MySQL, HTML, CSS and JavaScript**. The application demonstrates a database-driven water-consumer management system for maintaining consumer records, water connections, bills, payments and complaints.

The project uses a fictional Delhi Jal Board workflow and sample records. It is intended for local educational use, not as a production billing or payment system.

## Table of Contents

- [About the Project](#about-the-project)
- [Features](#features)
- [Technologies Used](#technologies-used)
- [System Requirements](#system-requirements)
- [Step-by-Step Setup](#step-by-step-setup)
- [Running the Application](#running-the-application)
- [Using the Application](#using-the-application)
- [Database Design](#database-design)
- [Project Structure](#project-structure)
- [Bill Calculation](#bill-calculation)
- [Testing Checklist](#testing-checklist)
- [Troubleshooting](#troubleshooting)
- [CBSE Project Information](#cbse-project-information)
- [Privacy and Limitations](#privacy-and-limitations)

## About the Project

The Delhi Jal Board Management System reduces manual record keeping by storing water-service information in a MySQL database and providing a Flask-based web interface for operations.

The system allows an administrator to:

- Register and manage water consumers.
- Link each consumer with a water meter and connection.
- Generate monthly bills using meter readings.
- Record payments and update bill status.
- Register and resolve consumer complaints.
- View operational summaries and recent activity on a dashboard.

The project demonstrates Python-MySQL integration, SQL joins, primary and foreign keys, cascade operations, input validation, CRUD operations and a responsive web interface.

## Features

### Dashboard

- Displays total consumers, bills, unpaid bills and unresolved complaints.
- Uses live MySQL data to show bill status and complaint status.
- Shows billed and collected amounts for the latest six months.
- Lists the six most recently generated bills.

### Consumer Management

- Add a consumer and associated water connection.
- Search records by consumer name, locality, contact number or consumer ID.
- Edit consumer and connection details.
- Delete a consumer and automatically remove dependent database records through cascades.

### Billing

- Select a consumer and billing month.
- Enter previous and current meter readings.
- Calculates water consumption and the bill amount.
- Prevents a current reading lower than the previous reading.
- Filters bills by consumer, bill ID or payment status.

### Payments

- Displays unpaid bills.
- Records the amount, payment mode and transaction reference.
- Marks the corresponding bill as **Paid**.
- Prevents payment for a bill that is already paid.

### Complaints

- Registers complaints under predefined categories.
- Updates complaint status and resolution details.
- Automatically records a resolution date when status is changed to **Resolved**.
- Deletes complaint records when required.

## Technologies Used

| Component | Technology |
|---|---|
| Programming language | Python 3.10 or newer |
| Web framework | Flask |
| Database | MySQL 8 or newer |
| Database library | mysql-connector-python |
| Front-end | HTML5, CSS3, Jinja2 |
| Browser scripting | JavaScript |
| Charts | Chart.js loaded from a CDN |
| Database management | MySQL Workbench or MySQL CLI |

## System Requirements

Before setup, install:

1. [Python 3.10 or newer](https://www.python.org/downloads/)
2. [MySQL Server 8 or newer](https://dev.mysql.com/downloads/mysql/)
3. A modern web browser such as Chrome, Edge or Firefox

MySQL Workbench is recommended but not mandatory.

Check Python and MySQL installations:

```bash
python --version
mysql --version
```

On Windows, the Python command may be `py` instead of `python`.

## Step-by-Step Setup

### 1. Download the Project

Clone the repository:

```bash
git clone https://github.com/Rohak1/DJB-DBMS.git
```

Move into the project directory:

```bash
cd DJB-DBMS
```

Alternatively, download the repository as a ZIP file from GitHub and extract it.

### 2. Create a Python Virtual Environment

On Windows:

```bash
py -m venv venv
venv\Scripts\activate
```

On macOS or Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

The terminal prompt should now show `(venv)`.

### 3. Install the Required Python Packages

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The packages installed are Flask and mysql-connector-python.

### 4. Start MySQL

Start the MySQL server using MySQL Workbench or your operating system's service manager.

If a MySQL root password was set during installation, keep it available for the following steps.

### 5. Import the Database

#### Option A: Using MySQL Workbench

1. Open MySQL Workbench.
2. Connect to the local MySQL server.
3. Open `database/delhi_jal_board.sql`.
4. Execute the complete script.

This script:

- Creates the `delhi_jal_board` database.
- Creates all required tables.
- Adds primary keys, foreign keys and validation constraints.
- Inserts demonstration records.

#### Option B: Using the MySQL Command Line

From the project directory, run:

```bash
mysql -u root -p < database/delhi_jal_board.sql
```

Enter the MySQL root password when prompted.

> **Warning:** The SQL script starts by dropping the project's existing tables. Running it again resets all application changes to the supplied sample data.

### 6. Configure the Database Password

Open `app.py` and find:

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "password",
    "database": "delhi_jal_board"
}
```

Replace `"password"` with the actual MySQL password for the configured user.

If MySQL uses a different host or username, update those values too. Do not commit a real database password to a public repository.

## Running the Application

Ensure the virtual environment is active and the current directory is the project folder.

On Windows:

```bash
py app.py
```

On macOS or Linux:

```bash
python3 app.py
```

Alternatively, use Flask:

```bash
flask --app app run
```

Open:

```text
http://127.0.0.1:5000
```

Stop the server with `Ctrl+C`.

## Using the Application

1. Open the dashboard to view the database summary.
2. Use **Consumers** to add, search, edit or delete consumer records.
3. Use **Bills** to generate a bill by providing a consumer, month and two meter readings.
4. Use **Payments** to record payment for an unpaid bill.
5. Use **Complaints** to register a service issue or update an existing complaint.

The navigation menu and flashing success or error messages are available throughout the application.

## Database Design

The database contains five main tables:

| Table | Purpose |
|---|---|
| `consumers` | Stores consumer identity, address, locality and connection classification |
| `water_connections` | Stores each meter number and links it to a consumer |
| `bills` | Stores billing month, meter readings, consumption, amount and status |
| `payments` | Stores payments against bills |
| `complaints` | Stores service complaints and resolution information |

### Relationships

- One consumer can have one water connection in this project.
- One consumer can have many bills and complaints.
- One water connection can have many bills.
- One bill can have a payment record.
- Deleting a parent consumer, connection or bill cascades through dependent records.

The database also uses:

- `ENUM` values for controlled categories and statuses.
- A `CHECK` constraint to ensure that contact numbers contain exactly 10 digits.
- A `CHECK` constraint to ensure current readings are not lower than previous readings.
- A unique constraint preventing duplicate bills for the same connection and billing month.
- A unique meter number and payment transaction reference.

## Project Structure

```text
DJB-DBMS/
├── app.py                         # Flask routes and database operations
├── database/
│   └── delhi_jal_board.sql        # Database schema and sample data
├── static/
│   ├── css/style.css              # Page styling and responsive layout
│   ├── js/script.js               # Confirmation prompts and Chart.js charts
│   └── images/                    # Optional project images
├── templates/
│   ├── base.html                  # Shared page layout
│   ├── index.html                 # Dashboard
│   ├── consumers.html             # Consumer management
│   ├── consumer_edit.html         # Consumer editing
│   ├── bills.html                 # Bill generation and listing
│   ├── payments.html              # Payment records
│   └── complaints.html            # Complaint management
├── screenshots/                   # Optional application screenshots
├── requirements.txt               # Python dependencies
├── requirements.md                # Human-readable system requirements
└── README.md
```

## Bill Calculation

The application uses an illustrative tariff for school demonstration:

```text
Water consumption = Current meter reading - Previous meter reading
Bill amount = 100 + (Water consumption × Applicable rate)
```

| Connection type | Rate per kL |
|---|---:|
| Domestic | ₹12 |
| Commercial | ₹35 |
| Industrial | ₹50 |

Example:

```text
Previous reading: 424
Current reading: 446
Consumption: 22 kL
Connection type: Domestic
Amount: 100 + (22 × 12) = ₹364
```

These values are fictional and not the official Delhi Jal Board tariff.

## Testing Checklist

After setup, verify the main workflows:

1. Confirm that the dashboard loads and displays sample totals.
2. Search for a consumer using the Consumers page.
3. Add a new consumer and verify that a connection is also created.
4. Generate a bill and verify the calculated amount.
5. Try generating a bill with an invalid lower current reading.
6. Record a payment and confirm that the bill status changes to Paid.
7. Register a complaint and update it to Resolved.
8. Confirm that deleting a record behaves as intended.

The supplied SQL script can reset the database to its original sample data if testing changes need to be removed.

## Troubleshooting

### `Access denied for user 'root'@'localhost'`

The password in `app.py` does not match the MySQL account password. Update `DB_CONFIG` or use the correct MySQL username.

### `Unknown database 'delhi_jal_board'`

The SQL setup script was not executed successfully. Import `database/delhi_jal_board.sql` again.

### `ModuleNotFoundError: No module named 'flask'`

Activate the virtual environment and install dependencies:

```bash
python -m pip install -r requirements.txt
```

### `No module named mysql.connector`

Install the package again:

```bash
python -m pip install mysql-connector-python
```

### Cannot connect to MySQL

- Confirm that the MySQL service is running.
- Check host, port, username and password.
- Confirm that the database name is `delhi_jal_board`.

### Charts do not appear

The dashboard loads Chart.js from the internet. Check the browser's internet connection or allow scripts from the CDN. The application itself can otherwise run locally.

## CBSE Project Information

This project is suitable for a Class 12 CBSE Computer Science practical and project submission. It demonstrates:

- Python programming and modular functions.
- Flask routing and Jinja templates.
- HTML forms and browser-side JavaScript.
- MySQL database creation and table design.
- SQL `CREATE`, `INSERT`, `SELECT`, `UPDATE` and `DELETE` operations.
- Primary key, foreign key and cascade relationships.
- Data validation and controlled ENUM values.
- CRUD operations in a complete application.
- Integration of Python with a relational database.

### Suggested Viva Questions

- What is a DBMS and how does it differ from a spreadsheet?
- Why are primary and foreign keys used?
- What is a cascade delete?
- What is the role of Flask in this project?
- How does Python connect to MySQL?
- What is a SQL join?
- What is a virtual environment?
- How is water consumption calculated?
- How are validation and user errors handled?
- What are the advantages of storing data in a relational database?

## Privacy and Limitations

- All names, addresses, phone numbers and email addresses in the SQL file are fictional.
- The application is for local educational use.
- It does not provide secure authentication.
- Payment processing is simulated; no real payment gateway is used.
- The fixed demo tariff is not an official tariff.
- Chart.js requires internet access unless hosted locally.
- The Flask secret key and database configuration are intended for development and should be replaced for any deployment.
