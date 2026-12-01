# BoxBonus — Customer Loyalty Rewards System

A Python/Flask web application for a factory that sells physical products in boxes. Customers create an account, enter a unique reward code found inside a purchased box, and earn points. The factory owner can monitor customers, points, code usage, and recent activity.

## Features

- Customer registration and secure password hashing.
- Unique, one-time product reward codes. Only a hash of each code is stored.
- Transaction-based redemption and a database uniqueness constraint to stop reuse.
- Points are credited automatically after successful validation.
- Admin dashboard with customer leaderboard, reward statistics, activity log, and code management.
- Admin can generate codes and disable unused codes.
- SQLite database; no external database server required.
- Automated tests for registration, redemption, duplicate redemption, invalid codes, and admin access.

## Technology stack

- Python 3.10+
- Flask
- SQLite
- HTML, Bootstrap 5, CSS
- `unittest` for automated tests

## Setup and run in VS Code

1. Install Python 3.10 or newer.
2. Extract the ZIP file.
3. Open the extracted `customer_loyalty_rewards` folder in VS Code.
4. Open VS Code Terminal (`Terminal` → `New Terminal`).
5. Create and activate a virtual environment:

   **Windows PowerShell**
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **Windows Command Prompt**
   ```bat
   py -m venv .venv
   .venv\Scripts\activate.bat
   ```

   **macOS/Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

6. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
7. Copy `.env.example` to `.env`. Change `SECRET_KEY` and `ADMIN_PASSWORD` before using outside a local demo.
8. Start the app:
   ```bash
   python app.py
   ```
9. Open `http://127.0.0.1:5000` in your browser.

The SQLite database is created automatically the first time the application starts.

## Open customer and admin sides on separate ports

Open two VS Code terminals and activate `.venv` in each. Run the customer site in the first terminal:

```powershell
$env:PORT = "5000"
$env:SESSION_COOKIE_NAME = "boxbonus_customer"
python app.py
```

Run the admin site in the second terminal:

```powershell
$env:PORT = "5001"
$env:SESSION_COOKIE_NAME = "boxbonus_admin"
python app.py
```

Then open `http://127.0.0.1:5000` for customers and `http://127.0.0.1:5001/admin/login` for the admin panel. Both app instances use the same SQLite database, while separate session-cookie names keep signing in on one side from signing out the other.

## Demo accounts and codes

There is no pre-created customer account. Register one through the home page.

For the local demonstration only:

- Admin page: `http://127.0.0.1:5000/admin/login`
- Username: `admin`
- Password: `admin123`
- Demo reward codes (each awards 10 points): `BOX-LOYAL-1001`, `BOX-LOYAL-1002`, `BOX-LOYAL-1003`

Change the admin credentials in `.env` before using the application beyond a classroom demo. The three demo codes are ensured at startup if they are missing, even when the database already contains other codes. Existing demo codes keep their current status if redeemed or disabled.

## How the purchase proof works

The factory prints a randomly generated, unique code on a tamper-evident insert or label placed inside each participating product box. The customer must possess the physical box to read the code. A code is not a receipt or a complete proof of retail payment; it proves possession of a valid factory-issued package code. The factory should distribute codes only through its authorized packaging and supply chain.

## How fraud and reuse are reduced

- Codes are high-entropy random values for production code generation.
- Only SHA-256 hashes are stored, so readable codes are not exposed in the database.
- Each code has a state: `unused`, `redeemed`, or `disabled`.
- Redemption runs inside an immediate SQLite transaction.
- The conditional update only changes `unused` codes; a second claim is rejected.
- A unique constraint on `redemptions.reward_code_id` provides an additional database-level guard.
- Passwords are stored as Werkzeug password hashes, not plain text.
- Admin routes require an admin session.

## Important production hardening

This is a classroom-ready local prototype, not a production security certification. Before a real launch, use HTTPS, a strong secret and admin password, CSRF protection, login/redeem rate limiting, audit monitoring, backups, secure cookie settings, controlled code printing, and a proper deployment server. Consider QR codes with signed identifiers, tamper-evident packaging, and anomaly detection. The demo admin credentials must be changed.

## Run automated tests

With the virtual environment active:

```bash
python -m unittest discover -s tests -v
```

The tests use a temporary SQLite database and do not modify your normal `loyalty.db`.

## Repository checklist

Required assignment documents are included:
- `ASSUMPTIONS.md`
- `AI_LOG.md`
- `ARCHITECTURE.md`
- `TEST_PLAN.md`

For the commit-history requirement, create several meaningful commits as you work (suggested sequence is in `GIT_GUIDE.md`). A ZIP cannot contain a genuine history of your own Git actions. Initialize Git and make the commits locally, then push to a public GitHub repository for submission. No deployed link is available for this local project.

## Suggested demo flow

1. Register a customer account.
2. Sign in and note the starting points.
3. Redeem `BOX-LOYAL-1001`.
4. Show that 10 points were added.
5. Try the same code again and show the duplicate-use rejection.
6. Sign in as admin and show the dashboard, customer leaderboard, and code status.
7. Generate a new code in the admin code manager and redeem it as a customer.
