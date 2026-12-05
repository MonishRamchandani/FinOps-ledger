from decimal import Decimal
from typing import Literal
import sqlite3
from fastapi import HTTPException
from fastapi import FastAPI
from pydantic import BaseModel, Field
from backend.database import get_transaction_by_id
from backend.database import update_transaction_status
from backend.database import insert_transaction
from backend.database import get_connection


app = FastAPI()


class Transaction(BaseModel):
    transaction_id: str
    amount: Decimal = Field(gt=0, decimal_places=2)
    currency: Literal["EUR"]

class StatusUpdate(BaseModel):
    status: Literal["completed", "failed"]

@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/transactions", status_code=201)
def create_transaction(transaction: Transaction):
    amount_cents = int(transaction.amount * 100)

    try:
        insert_transaction(
            transaction.transaction_id,
            amount_cents,
            transaction.currency
        )

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Transaction ID already exists"
        )

    return {
        "message": "Transaction created",
        "transaction_id": transaction.transaction_id,
        "amount": str(transaction.amount),
        "currency": transaction.currency,
        "status": "pending"
    }

@app.get("/transactions")
def get_transactions():
    connection = get_connection()

    rows = connection.execute(
        "SELECT * FROM transactions"
    ).fetchall()

    connection.close()

    return {"transactions": rows}

@app.get("/transactions/{transaction_id}")
def get_single_transaction(transaction_id: str):

    transaction = get_transaction_by_id(transaction_id)

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return {
        "transaction_id": transaction[0],
        "amount": str(Decimal(transaction[1]) / 100),
        "currency": transaction[2],
        "status": transaction[3]
    }


@app.patch("/transactions/{transaction_id}")
def change_transaction_status(
    transaction_id: str,
    update: StatusUpdate
):
    updated = update_transaction_status(
        transaction_id,
        update.status
    )

    if updated == 0:
        raise HTTPException(
            status_code=409,
            detail="Transaction not found or status cannot be changed"
        )

    return {
        "transaction_id": transaction_id,
        "status": update.status
    }