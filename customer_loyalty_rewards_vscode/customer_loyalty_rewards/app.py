import os
import secrets
import sqlite3
import hashlib
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.getenv("DATABASE_PATH", os.path.join(BASE_DIR, "loyalty.db"))
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "local-development-key-change-me")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
POINTS_PER_CODE = int(os.getenv("POINTS_PER_CODE", "10"))
PORT = os.getenv("PORT", "5000")
app.config["SESSION_COOKIE_NAME"] = os.getenv(
    "SESSION_COOKIE_NAME", f"boxbonus_session_{PORT}"
)


@contextmanager
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def hash_code(code):
    return hashlib.sha256(code.strip().upper().encode("utf-8")).hexdigest()


def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            points INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS reward_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code_hash TEXT NOT NULL UNIQUE,
            points INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'unused'
                CHECK(status IN ('unused', 'redeemed', 'disabled')),
            redeemed_by INTEGER REFERENCES customers(id),
            redeemed_at TEXT,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS redemptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL REFERENCES customers(id),
            reward_code_id INTEGER NOT NULL UNIQUE REFERENCES reward_codes(id),
            points_awarded INTEGER NOT NULL,
            redeemed_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS admin_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event TEXT NOT NULL,
            details TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """)
        # Ensure documented demo codes exist even in databases with custom codes.
        for code in ("BOX-LOYAL-1001", "BOX-LOYAL-1002", "BOX-LOYAL-1003"):
            db.execute(
                "INSERT OR IGNORE INTO reward_codes(code_hash, points, created_at) VALUES (?, ?, ?)",
                (hash_code(code), POINTS_PER_CODE, now())
            )


def customer_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "customer_id" not in session:
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("is_admin"):
            flash("Admin sign-in is required.", "warning")
            return redirect(url_for("admin_login"))
        return fn(*args, **kwargs)
    return wrapper


@app.route("/")
def index():
    if session.get("customer_id"):
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email, and a password of at least 8 characters.", "danger")
            return render_template("register.html")
        try:
            with get_db() as db:
                db.execute(
                    "INSERT INTO customers(name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
                    (name, email, generate_password_hash(password), now())
                )
            flash("Account created. Please sign in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("An account with that email already exists.", "danger")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with get_db() as db:
            customer = db.execute("SELECT * FROM customers WHERE email = ?", (email,)).fetchone()
        if customer and check_password_hash(customer["password_hash"], password):
            session.clear()
            session["customer_id"] = customer["id"]
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("index"))


@app.route("/dashboard")
@customer_required
def dashboard():
    with get_db() as db:
        customer = db.execute(
            "SELECT id, name, email, points, created_at FROM customers WHERE id = ?",
            (session["customer_id"],)
        ).fetchone()
        history = db.execute("""
            SELECT r.points_awarded, r.redeemed_at
            FROM redemptions r WHERE r.customer_id = ?
            ORDER BY r.id DESC
        """, (session["customer_id"],)).fetchall()
    return render_template("dashboard.html", customer=customer, history=history)


@app.route("/redeem", methods=["POST"])
@customer_required
def redeem():
    raw_code = request.form.get("code", "").strip().upper()
    if not raw_code or len(raw_code) > 80:
        flash("Enter a valid reward code.", "danger")
        return redirect(url_for("dashboard"))

    # A transaction and UNIQUE constraint make simultaneous/repeated claims safe.
    try:
        with get_db() as db:
            db.execute("BEGIN IMMEDIATE")
            code = db.execute(
                "SELECT * FROM reward_codes WHERE code_hash = ?",
                (hash_code(raw_code),)
            ).fetchone()
            if not code:
                db.rollback()
                flash(
                    "We couldn't find that code. Check each character and make sure it was issued for this rewards program.",
                    "danger"
                )
                return redirect(url_for("dashboard"))
            if code["status"] != "unused":
                db.rollback()
                flash("This code has already been used or disabled.", "danger")
                return redirect(url_for("dashboard"))

            changed = db.execute("""
                UPDATE reward_codes
                SET status = 'redeemed', redeemed_by = ?, redeemed_at = ?
                WHERE id = ? AND status = 'unused'
            """, (session["customer_id"], now(), code["id"])).rowcount
            if changed != 1:
                db.rollback()
                flash("This code is no longer available.", "danger")
                return redirect(url_for("dashboard"))

            db.execute(
                "UPDATE customers SET points = points + ? WHERE id = ?",
                (code["points"], session["customer_id"])
            )
            db.execute("""
                INSERT INTO redemptions(customer_id, reward_code_id, points_awarded, redeemed_at)
                VALUES (?, ?, ?, ?)
            """, (session["customer_id"], code["id"], code["points"], now()))
            db.execute(
                "INSERT INTO admin_events(event, details, created_at) VALUES (?, ?, ?)",
                ("code_redeemed", f"Customer ID {session['customer_id']} redeemed reward code ID {code['id']}", now())
            )
            db.commit()
        flash(f"Success! {code['points']} points have been added to your account.", "success")
    except sqlite3.Error:
        flash("The reward could not be processed. Please try again.", "danger")
    return redirect(url_for("dashboard"))


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if secrets.compare_digest(username, ADMIN_USERNAME) and secrets.compare_digest(password, ADMIN_PASSWORD):
            session.clear()
            session["is_admin"] = True
            return redirect(url_for("admin_dashboard"))
        flash("Incorrect admin credentials.", "danger")
    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    return redirect(url_for("index"))


@app.route("/admin")
@admin_required
def admin_dashboard():
    with get_db() as db:
        stats = {
            "customers": db.execute("SELECT COUNT(*) n FROM customers").fetchone()["n"],
            "codes": db.execute("SELECT COUNT(*) n FROM reward_codes").fetchone()["n"],
            "unused": db.execute("SELECT COUNT(*) n FROM reward_codes WHERE status='unused'").fetchone()["n"],
            "redeemed": db.execute("SELECT COUNT(*) n FROM reward_codes WHERE status='redeemed'").fetchone()["n"],
            "points": db.execute("SELECT COALESCE(SUM(points_awarded),0) n FROM redemptions").fetchone()["n"],
        }
        customers = db.execute(
            "SELECT name, email, points, created_at FROM customers ORDER BY points DESC, id DESC"
        ).fetchall()
        events = db.execute(
            "SELECT event, details, created_at FROM admin_events ORDER BY id DESC LIMIT 20"
        ).fetchall()
    return render_template("admin_dashboard.html", stats=stats, customers=customers, events=events)


@app.route("/admin/codes", methods=["GET", "POST"])
@admin_required
def admin_codes():
    generated_code = None
    if request.method == "POST":
        try:
            count = int(request.form.get("count", "1"))
            points = int(request.form.get("points", str(POINTS_PER_CODE)))
            if not 1 <= count <= 100 or not 1 <= points <= 10000:
                raise ValueError
        except ValueError:
            flash("Choose 1–100 codes and 1–10,000 points per code.", "danger")
            return redirect(url_for("admin_codes"))
        generated = []
        with get_db() as db:
            for _ in range(count):
                code = "BOX-" + secrets.token_hex(5).upper()
                db.execute(
                    "INSERT INTO reward_codes(code_hash, points, created_at) VALUES (?, ?, ?)",
                    (hash_code(code), points, now())
                )
                generated.append(code)
            db.execute(
                "INSERT INTO admin_events(event, details, created_at) VALUES (?, ?, ?)",
                ("codes_generated", f"Generated {count} reward code(s), {points} points each", now())
            )
        # Codes are displayed once only; store/print them securely for packaging.
        generated_code = generated
        flash("Codes generated. Copy and store them securely; they are shown only once.", "success")
    with get_db() as db:
        codes = db.execute(
            "SELECT id, points, status, redeemed_at, created_at FROM reward_codes ORDER BY id DESC LIMIT 100"
        ).fetchall()
    return render_template("admin_codes.html", codes=codes, generated=generated_code)


@app.route("/admin/codes/<int:code_id>/disable", methods=["POST"])
@admin_required
def disable_code(code_id):
    with get_db() as db:
        result = db.execute(
            "UPDATE reward_codes SET status='disabled' WHERE id=? AND status='unused'",
            (code_id,)
        )
        if result.rowcount:
            db.execute(
                "INSERT INTO admin_events(event, details, created_at) VALUES (?, ?, ?)",
                ("code_disabled", f"Disabled unused reward code ID {code_id}", now())
            )
            flash("Unused code disabled.", "success")
        else:
            flash("Code was not found or has already been redeemed.", "warning")
    return redirect(url_for("admin_codes"))


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=int(PORT), debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
