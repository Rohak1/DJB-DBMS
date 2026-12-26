# Delhi Jal Board DBMS

A simple Class 12 Computer Science project made with Python, Flask and MySQL. It stores sample consumer, water connection, bill, payment and complaint records.

## Requirements
- Python 3.10 or newer
- MySQL Server
- A web browser

## 1. Create the database
You do not need to do anything. The first time you start the app (step 4) it connects to MySQL and, if the database is missing, creates `delhi_jal_board`, all six tables and the sample records by running `database/delhi_jal_board.sql`. If the tables already exist, nothing is changed.

To reset everything back to the sample data, open `database/delhi_jal_board.sql` in MySQL Workbench and run it. It drops the tables first, so you lose any changes you made.

## 2. Set the MySQL password
Open `app.py` and edit `DB_CONFIG`. Replace `password` with the password for your local MySQL `root` user.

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

## Logging in
Opening the website shows the login page. There are two kinds of user:

| User | How to get in | What they see |
|---|---|---|
| **Admin** | Choose *Admin*, name `admin`, password `admin123` | The full dashboard (consumers, bills, payments, complaints) |
| **Consumer** | Choose *Consumer* and log in with their full name and password. Every sample consumer and every consumer added by the admin gets the password `consumer123`. A new person can also use *Sign up* and choose their own password. | My Account, My Bills (with online payment) and My Complaints, showing only their own records |

Logins are stored in the `users` table (username, password, role, consumer_id). When someone logs in, the app looks up the row for that username and role and checks that the stored password is equal to the typed one.

## Project structure
- `app.py` – Flask routes, login system, validation and database queries for each page.
- `templates/` – Jinja page layouts and forms.
- `static/css/style.css` – shared layout and responsive dashboard styling.
- `static/js/script.js` – form confirmations and dashboard charts.
- `database/delhi_jal_board.sql` – schema definitions (six tables) and demonstration records.
- `templates/login.html` – login / signup page. `templates/user_*.html` – consumer pages.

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
6. `users` – login name, password and role (admin or consumer) of everyone who can log in.

This is a school demonstration project. The sample names and contact details are fictional. The application is intended to run locally and is not designed for public deployment.
