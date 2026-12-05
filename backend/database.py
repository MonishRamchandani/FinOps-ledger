import sqlite3
from pathlib import Path

import os

DB_PATH = Path(
    os.environ.get(
        "FINOPS_DB_PATH",
        str(Path(__file__).resolve().parent.parent / "finops.db")
    )
)


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id TEXT PRIMARY KEY,
                amount INTEGER NOT NULL CHECK (amount > 0),
                currency TEXT NOT NULL CHECK (currency = 'EUR'),
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'completed', 'failed'))
            )
        """)

def insert_transaction(transaction_id, amount, currency):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO transactions
            (transaction_id, amount, currency)
            VALUES (?, ?, ?)
            """,
            (transaction_id, amount, currency)
        )

def get_transaction_by_id(transaction_id):
    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT transaction_id, amount, currency, status
            FROM transactions
            WHERE transaction_id = ?
            """,
            (transaction_id,)
        ).fetchone()

        return row

    finally:
        connection.close()

def update_transaction_status(transaction_id, status):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE transactions
            SET status = ?
            WHERE transaction_id = ?
            AND status = 'pending'
            """,
            (status, transaction_id)
        )

        connection.commit()
        return cursor.rowcount

    finally:
        connection.close()