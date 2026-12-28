import sqlite3
from pathlib import Path


# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database location
DATABASE_PATH = BASE_DIR / "data" / "invoices.db"


def get_connection():
    """Create a safe database connection."""

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    return connection


def create_database():
    """Create the invoice database and table."""

    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS invoices (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                vendor TEXT NOT NULL,

                invoice_number TEXT NOT NULL,

                invoice_date TEXT,

                due_date TEXT,

                total TEXT,

                currency TEXT DEFAULT 'INR',

                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_invoice(invoice):
    """Save a verified invoice record."""

    if not isinstance(invoice, dict):
        raise ValueError("Invalid invoice data.")

    vendor = invoice.get("vendor")
    invoice_number = invoice.get("invoice_number")

    if not vendor or not str(vendor).strip():
        raise ValueError("Vendor name is required.")

    if not invoice_number or not str(invoice_number).strip():
        raise ValueError("Invoice number is required.")

    create_database()

    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO invoices (
                vendor,
                invoice_number,
                invoice_date,
                due_date,
                total,
                currency
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            str(vendor).strip(),
            str(invoice_number).strip(),
            invoice.get("invoice_date"),
            invoice.get("due_date"),
            invoice.get("total"),
            invoice.get("currency", "INR")
        ))

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


def get_all_invoices():
    """Retrieve all previously saved invoices."""

    create_database()

    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT *
            FROM invoices
            ORDER BY id DESC
        """)

        records = [
            dict(row)
            for row in cursor.fetchall()
        ]

        return records

    finally:
        connection.close()