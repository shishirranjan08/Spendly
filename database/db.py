import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from werkzeug.security import generate_password_hash

DB_PATH = Path(__file__).resolve().parent.parent / "expense_tracker.db"

CATEGORIES = (
    "Food",
    "Transport",
    "Bills",
    "Health",
    "Entertainment",
    "Shopping",
    "Other",
)


def get_db():
    """Return a new SQLite connection. The caller must close it."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create the tables if they don't exist yet."""
    with closing(get_db()) as conn, conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT (datetime('now'))
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id),
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT,
                created_at TEXT DEFAULT (datetime('now'))
            )
            """
        )


def seed_db():
    """Insert a demo user and sample expenses, unless any user already exists."""
    with closing(get_db()) as conn, conn:
        if conn.execute("SELECT 1 FROM users LIMIT 1").fetchone():
            return

        # Werkzeug's default method (scrypt) is missing from some Python builds,
        # including the macOS system Python 3.9.
        password_hash = generate_password_hash("demo123", method="pbkdf2:sha256")
        user_id = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("Demo User", "demo@spendly.com", password_hash),
        ).lastrowid

        # (day of the current month, amount, category, description)
        expenses = [
            (2, 450.0, "Food", "Groceries"),
            (5, 180.0, "Transport", "Metro card recharge"),
            (8, 1850.0, "Bills", "Electricity bill"),
            (11, 620.0, "Health", "Pharmacy"),
            (15, 499.0, "Entertainment", "Movie tickets"),
            (19, 2199.0, "Shopping", "Running shoes"),
            (23, 300.0, "Other", "Birthday gift"),
            (27, 875.5, "Food", "Dinner with friends"),
        ]
        today = date.today()
        conn.executemany(
            "INSERT INTO expenses (user_id, amount, category, date, description) "
            "VALUES (?, ?, ?, ?, ?)",
            [
                (user_id, amount, category, today.replace(day=day).isoformat(), description)
                for day, amount, category, description in expenses
            ],
        )


def get_user_by_email(email):
    """Return the user row with this email, or None."""
    with closing(get_db()) as conn:
        return conn.execute(
            "SELECT id, name, email, password_hash, created_at FROM users WHERE email = ?",
            (email,),
        ).fetchone()


def create_user(name, email, password):
    """Insert a user with a hashed password and return the new id.

    Raises sqlite3.IntegrityError if the email is already registered.
    """
    password_hash = generate_password_hash(password, method="pbkdf2:sha256")
    with closing(get_db()) as conn, conn:
        return conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name, email, password_hash),
        ).lastrowid
