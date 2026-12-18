
import os
import hmac
import hashlib

import pytest
from fastapi.testclient import TestClient
from database import engine
from sqlalchemy.orm import sessionmaker


from main import app, verify_api_key
from database import Base, get_db


# Use a separate in-memory SQLite database for isolated tests.
test_engine = engine
TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)

    yield test_client

    test_client.close()
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


API_HEADERS = {"X-API-Key": os.getenv("API_KEY")}


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200


def test_missing_api_key(client):
    response = client.get("/orders")
    assert response.status_code == 401


def test_invalid_api_key(client):
    response = client.get(
        "/orders",
        headers={"X-API-Key": "wrong_key"}
    )
    assert response.status_code == 403


def test_create_order(client):
    response = client.post(
        "/orders",
        headers=API_HEADERS,
        json={"customer": "Arun", "amount": 1300}
    )
    assert response.status_code == 201
    assert response.json()["customer"] == "Arun"


def test_get_orders(client):
    client.post(
        "/orders",
        headers=API_HEADERS,
        json={"customer": "Priya", "amount": 3000}
    )

    response = client.get("/orders", headers=API_HEADERS)
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_missing_order(client):
    response = client.get("/orders/999", headers=API_HEADERS)
    assert response.status_code == 404


def test_duplicate_customer(client):
    client.post(
        "/orders",
        headers=API_HEADERS,
        json={"customer": "Arun", "amount": 1300}
    )

    response = client.post(
        "/orders",
        headers=API_HEADERS,
        json={"customer": "Arun", "amount": 1500}
    )
    assert response.status_code == 409


def test_update_order(client):
    created = client.post(
        "/orders",
        headers=API_HEADERS,
        json={"customer": "Arun", "amount": 1300}
    )

    order_id = created.json()["id"]

    response = client.put(
        f"/orders/{order_id}",
        headers=API_HEADERS,
        json={"customer": "Arun", "amount": 2000}
    )

    assert response.status_code == 200
    assert response.json()["amount"] == 2000


def test_delete_order(client):
    created = client.post(
        "/orders",
        headers=API_HEADERS,
        json={"customer": "Arun", "amount": 1300}
    )

    order_id = created.json()["id"]

    response = client.delete(
        f"/orders/{order_id}",
        headers=API_HEADERS
    )

    assert response.status_code == 200


def test_invalid_order_amount(client):
    response = client.post(
        "/orders",
        headers=API_HEADERS,
        json={"customer": "Arun", "amount": 0}
    )
    assert response.status_code == 422


def test_valid_webhook(client):
    body = b'{"event":"order.created","order_id":101}'

    signature = hmac.new(
        os.getenv("WEBHOOK_SECRET").encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    response = client.post(
        "/webhooks/order-events",
        content=body,
        headers={
            "Content-Type": "application/json",
            "X-Signature": signature
        }
    )

    assert response.status_code == 200


def test_invalid_webhook(client):
    body = b'{"event":"order.created","order_id":101}'

    response = client.post(
        "/webhooks/order-events",
        content=body,
        headers={"X-Signature": "invalid_signature"}
    )

    assert response.status_code == 401
