# Delhi Jal Board DBMS

A simple Class 12 Computer Science project made with Python, Flask and MySQL. It stores sample consumer, water connection, bill, payment and complaint records.

## Requirements
- Python 3.10 or newer
- MySQL Server
- A web browser

## 1. Create the database
1. Open MySQL Workbench (or the MySQL command line).
2. Open and run `database/delhi_jal_board.sql` once.
3. The SQL file creates the `delhi_jal_board` database, all five tables and sample records. It also drops existing tables first, so do not run it again if you want to keep changes you have made.

## 2. Set the MySQL password
Open `app.py` and edit `DB_CONFIG`. Replace `your_mysql_password` with the password for your local MySQL `root` user.

## 3. Install Python packages
Open a terminal in this project folder and run:

```bash
pip install -r requirements.txt
```

## 4. Start the website

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Project structure
- `app.py` – Flask routes, validation and database queries for each page.
- `templates/` – Jinja page layouts and forms.
- `static/css/style.css` – shared layout and responsive dashboard styling.
- `static/js/script.js` – form confirmations and dashboard charts.
- `database/delhi_jal_board.sql` – schema definitions and demonstration records.

## Main features
- Dashboard with consumer, bill, unpaid-bill and complaint counts, plus billing and status charts.
- Add, search, edit and delete consumers.
- Generate bills using a simple fictional water tariff.
- Record payments and mark the related bill as Paid.
- Register complaints, update their status and delete records.

## Database tables
1. `consumers` – consumer contact and connection details.
2. `water_connections` – meter details linked to a consumer.
3. `bills` – monthly meter readings and bill amount.
4. `payments` – payment details linked to a bill.
5. `complaints` – complaints and their resolution status.

This is a school demonstration project. The sample names and contact details are fictional. The application is intended to run locally and is not designed for public deployment.
