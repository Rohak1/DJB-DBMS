# Delhi Jal Board: SQL Database Management System

A locally hosted DBMS that simulates how a water utility department keeps records of **consumers, water connections, bills, payments and complaints**. Built as a CBSE Class 12 Computer Science project.

**Stack:** MySQL · Python 3 · Flask · mysql-connector-python · HTML5 / CSS3 / JavaScript
Runs completely on `localhost`. No cloud services, no paid tools, no JavaScript frameworks.

> All consumer names, phone numbers and e-mail addresses in the sample data are **fictional**. The water tariff is a simplified one made up for this project and is not the official DJB tariff.

---

## Features

| Module | What you can do |
|---|---|
| **Dashboard** | Total consumers, active connections, pending bills, outstanding amount, open complaints, plus two charts (consumers by locality, billed vs collected) |
| **Consumers** | Add, view, edit, delete; search by ID, name, locality or phone; filter by locality, status and connection type |
| **Bills** | Generate a bill from meter readings (usage and amount are calculated automatically); search by Bill ID / Consumer ID / name; filter by status and month; delete |
| **Payments** | Register a payment against a bill (the bill becomes *Paid*); view and search payment history; filter by payment mode |
| **Complaints** | Register, search, filter, update status, record resolution details, delete |

Other things the project does:
- Every button and form talks to the Flask backend, and every record comes from MySQL (no hard-coded table data).
- All SQL uses **parameterised queries** (`%s` placeholders).
- Input is validated on the server (phone = 10 digits, valid dates, valid choices, readings, amounts, etc.) and errors are shown in the page.
- Related records are protected by **foreign keys**. Deleting a consumer also deletes its meter, bills, payments and complaints (`ON DELETE CASCADE`).
- Bills past their due date are marked **Overdue** automatically.
- Adding a payment or a consumer uses a **transaction**, so the two related inserts/updates succeed or fail together.

## Project structure

```
Delhi-Jal-Board-DBMS/
├── app.py                  Flask routes, input validation
├── database.py             All MySQL functions (connection, queries)
├── requirements.md         Full setup guide
├── requirements.txt        pip install -r requirements.txt
├── README.md
├── database/
│   └── delhi_jal_board.sql Creates the database, tables and sample data
├── templates/              HTML pages (Jinja2)
│   ├── base.html           Sidebar, header, confirm dialog (shared layout)
│   ├── index.html          Dashboard
│   ├── consumers.html
│   ├── bills.html
│   ├── payments.html
│   └── complaints.html
├── static/
│   ├── css/style.css
│   ├── js/script.js        Shared helpers (API calls, toasts, modals)
│   ├── js/dashboard.js     One JS file per page
│   ├── js/consumers.js
│   ├── js/bills.js
│   ├── js/payments.js
│   ├── js/complaints.js
│   └── images/
└── screenshots/            Add your own screenshots here
```

## Database design

```
consumers (1) ──< water_connections (1) ──< bills (1) ──< payments
    │                                          │
    ├──────────────────────────────────────────┘   (bills also reference consumers)
    └──< complaints
```

| Table | Primary key | Foreign keys | Notable constraints |
|---|---|---|---|
| `consumers` | `consumer_id` | none | `contact_number` must be 10 digits; `ENUM` for type and status |
| `water_connections` | `connection_id` | `consumer_id` → consumers | `meter_number` UNIQUE |
| `bills` | `bill_id` | `consumer_id` → consumers, `connection_id` → water_connections | `current_reading >= previous_reading`; one bill per connection per month |
| `payments` | `payment_id` | `bill_id` → bills | `transaction_reference` UNIQUE |
| `complaints` | `complaint_id` | `consumer_id` → consumers | `ENUM` for category and status |

Compared with the suggested schema, one extra column `resolution_details` was added to `complaints` so that the way a complaint was resolved can be recorded.

**Billing rule (simplified):** `amount = ₹100 fixed charge + rate × kilolitres used`, with rate ₹12 (Domestic), ₹35 (Commercial) or ₹50 (Industrial) per kL. The due date is the 20th of the month after the billing month. Bills are paid in full.

## Setup and run (Windows)

Full details are in [`requirements.md`](requirements.md). In short:

1. Install **Python 3.9+** (tick *Add to PATH*) and **MySQL Server 8.0.16+**.
2. Install the packages:
   ```
   pip install -r requirements.txt
   ```
3. Put your MySQL root password in `DB_CONFIG` inside `database.py`.
4. The database is created automatically the first time you start the app. (To reset it to the sample data, run `database/delhi_jal_board.sql` from MySQL Workbench.)
5. Start the app:
   ```
   python app.py
   ```
6. Open <http://127.0.0.1:5000>.

## API routes

The pages call these routes using `fetch()`. All responses are JSON.

| Method | Route | Purpose |
|---|---|---|
| GET | `/api/dashboard` | Dashboard numbers and chart data |
| GET | `/api/consumers?search=&locality=&status=&type=` | List / search / filter consumers |
| GET | `/api/consumers/<id>` | One consumer with meter, bills and complaints |
| POST | `/api/consumers` | Add consumer and meter |
| PUT | `/api/consumers/<id>` | Edit consumer |
| DELETE | `/api/consumers/<id>` | Delete consumer (and related records) |
| GET | `/api/localities` | Distinct localities for the filter |
| GET | `/api/consumers/<id>/billing-info` | Meter and last reading for bill generation |
| GET | `/api/bills?search=&status=&month=` | List / search / filter bills |
| GET | `/api/bills/<id>` | One bill |
| POST | `/api/bills` | Generate a bill |
| DELETE | `/api/bills/<id>` | Delete a bill |
| GET | `/api/payments?search=&mode=` | Payment history |
| POST | `/api/payments` | Register a payment |
| GET | `/api/complaints?search=&status=&category=` | List / search / filter complaints |
| POST | `/api/complaints` | Register a complaint |
| PUT | `/api/complaints/<id>` | Update status and resolution |
| DELETE | `/api/complaints/<id>` | Delete a complaint |

## How the pieces connect (useful for the viva)

1. The browser opens a page, e.g. `/consumers`. Flask returns the HTML from `templates/`.
2. The page's JavaScript calls `fetch("/api/consumers")`.
3. The route in `app.py` validates the input and calls a function in `database.py`.
4. That function runs a parameterised SQL query through `mysql-connector-python` and returns rows.
5. Flask sends the rows back as JSON and the JavaScript draws the table.

## Possible improvements

- User login for staff (admin / clerk roles)
- Partial payments and slab-based tariffs
- Export reports to PDF or Excel
- Paginated tables for very large data

## Disclaimer

This is an educational project. It is not affiliated with the Delhi Jal Board or the Government of NCT of Delhi.
