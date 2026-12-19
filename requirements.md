# Requirements and Setup Guide

This file lists everything needed to run the **Delhi Jal Board DBMS** on a Windows PC, and the exact steps to install and start it.

---

## 1. Software requirements

### External software (install separately)

| Software | Version | Purpose |
|---|---|---|
| **Python** | 3.9 or newer (3.10+ recommended) | Runs the Flask backend |
| **MySQL Server** | 8.0.16 or newer | Stores all the data. Version 8.0.16+ is needed because the `CHECK` constraints in the tables are enforced from that version |
| MySQL Workbench *(optional)* | 8.0 | Easy way to run the `.sql` file and look at the tables |
| A web browser | Chrome, Edge or Firefox | Shows the user interface |

### Third-party Python packages (installed with `pip`)

| Package | Purpose |
|---|---|
| `Flask` | Web framework: serves the pages and the `/api/...` routes |
| `mysql-connector-python` | Lets Python talk to the MySQL database |

Flask automatically installs its own helpers (Werkzeug, Jinja2, itsdangerous, click, blinker, MarkupSafe). You do not need to install these yourself.

### Python built-in modules (nothing to install)

| Module | Used in | Purpose |
|---|---|---|
| `datetime` | `app.py`, `database.py` | Dates, due-date calculation, validation |
| `decimal` | `database.py` | Converts MySQL `DECIMAL` amounts to normal numbers |
| `re` | `app.py` | Regular expressions to validate phone numbers, e-mail and month |

---

## 2. Installation steps (Windows)

### Step 1: Install Python
1. Download Python from <https://www.python.org/downloads/>.
2. In the installer, **tick "Add python.exe to PATH"**, then click *Install Now*.
3. Check in Command Prompt:
   ```
   python --version
   ```

### Step 2: Install MySQL Server
1. Download *MySQL Installer for Windows* from <https://dev.mysql.com/downloads/installer/>.
2. Choose **Server only** (or *Developer Default* if you also want Workbench).
3. When asked, set a **root password** and remember it.
4. Finish the installation. MySQL runs as a Windows service.

### Step 3: Open the project folder
```
cd path\to\Delhi-Jal-Board-DBMS
```

### Step 4: Create a virtual environment (recommended)
```
python -m venv venv
venv\Scripts\activate
```

### Step 5: Install the Python packages
```
pip install -r requirements.txt
```
or, without the file:
```
pip install Flask mysql-connector-python
```

---

## 3. Database configuration

Open `database.py` and change the password in `DB_CONFIG` to the root password you set while installing MySQL:

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_mysql_password",   # <-- change this
    "database": "delhi_jal_board",
}
```

---

## 4. Initialise the database

**The easy way:** you can skip this step. When you start the app with `python app.py` (Step 5), it creates the `delhi_jal_board` database, the tables and the sample data automatically if they do not exist yet. If they already exist, nothing is changed. You only need the correct password in `database.py` and MySQL running.

**Manual way** (optional, or to reset the data):

The file `database/delhi_jal_board.sql` creates the database `delhi_jal_board`, all five tables and the sample records.

> **Warning:** running this file again deletes the existing tables and restores the original sample data.

**Option A: MySQL Workbench**
1. Open Workbench and connect to your local server.
2. Choose *File → Open SQL Script…* and select `database/delhi_jal_board.sql`.
3. Click the lightning-bolt **Execute** button.

**Option B: Command Prompt** (not PowerShell)
```
"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p < database\delhi_jal_board.sql
```
Enter your password when asked. (If the folder name differs on your PC, adjust the path.)

**Option C: MySQL command-line client**
```
mysql> source C:/path/to/Delhi-Jal-Board-DBMS/database/delhi_jal_board.sql
```

To check that it worked:
```sql
USE delhi_jal_board;
SELECT COUNT(*) FROM consumers;   -- should show 26
```

---

## 5. Run the application

With the virtual environment active, in the project folder:
```
python app.py
```
Then open <http://127.0.0.1:5000> in your browser. Press `Ctrl + C` in the terminal to stop the server.

---

## 6. Troubleshooting

| Problem | Fix |
|---|---|
| `'python' is not recognized` | Reinstall Python and tick *Add python.exe to PATH* |
| `ModuleNotFoundError: No module named 'flask'` | Activate the virtual environment, then run `pip install -r requirements.txt` |
| Pages open but show *"Cannot connect to MySQL"* | The password in `database.py` is wrong, the MySQL service is not running, or the SQL script has not been run yet |
| `Unknown database 'delhi_jal_board'` | Run `database/delhi_jal_board.sql` (Step 4 above) |
| `Authentication plugin 'caching_sha2_password'` error | Update the package: `pip install --upgrade mysql-connector-python` |
| Port 5000 already in use | Change the last line of `app.py` to `app.run(debug=True, port=5001)` |
