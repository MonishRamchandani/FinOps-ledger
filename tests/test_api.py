from fastapi.testclient import TestClient
from backend.main import app
import pytest
from fastapi.testclient import TestClient
from backend import database


client = TestClient(app)


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_finops.db"

    monkeypatch.setattr(database, "DB_PATH", test_db)

    database.initialize_database()

    with TestClient(app) as test_client:
        yield test_client

def test_create_transaction(client):
    response = client.post(
        "/transactions",
        json={
            "transaction_id": "TEST-001",
            "amount": "100.50",
            "currency": "EUR"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["transaction_id"] == "TEST-001"
    assert data["status"] == "pending"

def test_duplicate_transaction(client):
    transaction = {
        "transaction_id": "TEST-002",
        "amount": "200.00",
        "currency": "EUR"
    }

    first = client.post("/transactions", json=transaction)

    second = client.post("/transactions", json=transaction)

    assert first.status_code == 201
    assert second.status_code == 409

def test_update_transaction_status(client):
    transaction = {
        "transaction_id": "TEST-003",
        "amount": "150.00",
        "currency": "EUR"
    }

    created = client.post("/transactions", json=transaction)
    assert created.status_code == 201

    updated = client.patch(
        "/transactions/TEST-003",
        json={"status": "completed"}
    )
    assert updated.status_code == 200

    retrieved = client.get("/transactions/TEST-003")
    assert retrieved.json()["status"] == "completed"

    repeated = client.patch(
        "/transactions/TEST-003",
        json={"status": "failed"}
    )
    assert repeated.status_code == 409